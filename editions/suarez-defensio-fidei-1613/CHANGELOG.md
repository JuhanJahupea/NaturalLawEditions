# Changelog: suarez-defensio-fidei-1613

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 21 flags read, 14 kept, 5 revised (type 1, severity 3, note only 1), 2 dropped (adequate 2). The layer had 21 flags and has 19.

## 1.3 (2026-12-23)

- English layer (`layers/english.json`, new): the Carnegie translation (1944) as Liberty Fund prints it, ed. Thomas Pink (2015); source and method as in the *De legibus* changelog (1.2). 70 units, all with English; 400 groups (248 one to one); 60 subheadings and Suárez's own 3 notes (marked "*") as the units' notes. Left out: 80 notes of the translators and of Pink, 91 bracketed references and 43 gap marks. Kept, in their brackets: 157 words the translators supply.
- Translation flags: 21 in 18 units (mistranslation 16, shift 2, terminology 1, addition 1, false friend 1; severity 1: 5, 2: 12, 3: 4; severity 1: worth knowing; 2: changes the sense of the sentence; 3: changes the doctrine or an argument). One is the dateline of the dedication (Ded.2): the Latin has 1612, the English 1613. Readers and method as in the *De legibus* changelog. Machine judgements, not checked by hand.
- The text, the units and the reuse tables do not change.

## 1.2 (2026-12-22)

- Reuse tables against Bellarmine (`tools/transcription/suarez_shared.py dfib`, every candidate read by Claude Sonnet in `suarez_merge.py`; 13 candidates, 11 kept): the *Tractatus de potestate summi pontificis* (1610) 10 rows (7 match, 3 possible); *De laicis* 1 (possible). The *De laicis* table names the dates: the collection holds the Paris print of 1620, later than the *Defensio*. Each row links to the unit of the Bellarmine edition it comes from.

## 1.1 (2026-12-19)

- Reuse tables, Latin against Latin (`tools/transcription/suarez_shared.py`, `suarez_merge.py`): 18 candidates read by Claude Sonnet; 9 rows. Aquinas, *Summa theologiae*: 6 (all possible). *De legibus* 1612: 2 (III.1.9 and III.32.3). Cicero: 1. Aquinas: Aquinas, *Summa theologiae* I-II qq. 90–97 and II-II qq. 1–16, 34–43, 57–60, Leonine text from the Corpus Thomisticum (`tools/transcription/aquinas_sources.py`, 1,575 segments, one per objection, sed contra, response and reply).
- Divergences: one place where Suárez answers a question of the *Summa* differently (partly). Claude Sonnet screened 67 units against Aquinas and *De legibus*; Claude Opus read the 4 it flagged. None against *De legibus*.
- Glosses: none (no Greek).
- English layer and translation flags: not yet (the OLL PDF of *Selections from Three Works*).

## 1.0 (2026-12-18)

First version. Built by `tools/transcription/suarez_data.py DFI13` and `tools/convert_suarez_defensio_fidei_1613.py` (shared code in `tools/suarez_convert.py`).

- Base: the first edition (Coimbra: Diego Gomez de Loureyro, 1613), Boston College copy (archive.org defensiofideicat00suar). The parts Liberty Fund prints: Book III, chapters 5 and 23; Book VI, chapter 4 (`provenance/PLAN.md`).
- Transcription: 40 pages read by Claude Sonnet; Claude Opus read 19 again and made 136 corrections and replaced 10 margins (`texts/suarez-defensio-fidei-1613/README.md`).
- Units: the title page (Tit), the dedication (Ded.1–2), and the numbered paragraphs (III.5.1 ... VI.4.n). 70 units, median 1,567 characters, longest 2,470.
- III.5: the print has no § 14. Carnegie's § 13 begins at "Quę omnia rectê confirmant", an unnumbered paragraph inside the print's § 12: it is III.5.13, and the print's 13 is III.5.14. From 15 on the numbers agree.
- Page 338 is printed "344"; the edition gives the true number.
- Reading text: long s as s; line-end hyphens joined; a word the print breaks at a line end without a hyphen is joined where the whole is a word of the three transcriptions and a part is not, or where both parts are words, the whole occurs three times and the two never stand side by side within a line (265 joins); a space after commas, colons and semicolons; tildes, accents, ligatures, e caudata, q́ and "q;" as printed.
- The §§ of a chapter are numbered in order, as Carnegie numbers them ("The Latin text incorrectly has '34'"). Where the print's number differs, or the print leaves the paragraph unnumbered, the unit's margin opens with "[printed § n]" or "[printed without number]".
- English layer: not yet. It waits for the Online Library of Liberty PDF of *Selections from Three Works* (OLL answers 403 to this session).
