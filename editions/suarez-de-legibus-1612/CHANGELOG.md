# Changelog: suarez-de-legibus-1612

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 239 flags read, 187 kept, 38 revised (type 6, severity 32, note only 0), 14 dropped (adequate 14). The layer had 239 flags and has 225.

## 1.2 (2026-12-23)

- English layer (`layers/english.json`, new): the Carnegie translation (1944) by Gwladys L. Williams, Ammi Brown and John Waldron, with certain revisions by Henry Davis, S.J., as Liberty Fund prints it in *Selections from Three Works*, ed. Thomas Pink (2015), with Pink's silent corrections. `tools/transcription/suarez_en_extract.py` takes it from the Online Library of Liberty XML (title 2740) into `provenance/english_carnegie.json`; `tools/transcription/suarez_en_align.py`, which the converter runs, aligns it by sentence. 812 units, all with English; 4,860 groups (3,009 one to one); 720 subheadings (the translators' renderings of Suárez's side notes) as the units' notes. The panel gives the Liberty Fund page where the English of a unit begins. Left out: 795 notes of the translators and of Pink, 736 bracketed references and 39 gap marks of the translators. Kept, in their brackets: 1,502 words the translators supply for the sense. A modern translation, used under the collection's academic and fair-use terms.
- The Prooemium (12 English paragraphs, 7 Latin units) and the introductions of Books I, II and VII are aligned as one sequence each. In II.6.19–24 and II.14.18–19 Carnegie divides and joins §§; the English is aligned across each run, with the Latin unit starts as boundaries.
- The witness note now says where the §§ of the units differ from Carnegie's: II.6.19–24 (Carnegie divides § 19 in two and joins §§ 23 and 24) and II.14.18–19 (Carnegie's § 19 begins inside § 18). No unit id changes.
- Translation flags: 239 in 207 units (mistranslation 165, terminology 39, shift 21, addition 11, false friend 3; severity 1: 92, 2: 138, 3: 9; severity 1: worth knowing; 2: changes the sense of the sentence; 3: changes the doctrine or an argument). 33 readers (Claude Sonnet) read the 6,164 alignment groups of the three editions in 66 batches, for the sense only (`tools/transcription/TRANSLATE_CHECK_PROMPT_SUA.md`); `tools/transcription/suarez_en_flags.py merge` put the flags into the layers. Machine judgements, not checked by hand.
- The text, the units and the reuse tables do not change.

## 1.1 (2026-12-19)

- Reuse tables, Latin against Latin (`tools/transcription/suarez_shared.py`, `suarez_merge.py`): shared word runs, then every candidate read by Claude Sonnet (keep, weak or drop). 205 candidates; 133 rows. Aquinas, *Summa theologiae*: 75 (27 match, 48 possible). Digest: 34. Cicero: 13. Codex: 9. Institutes: 2. The source of the Aquinas table: Aquinas, *Summa theologiae* I-II qq. 90–97 and II-II qq. 1–16, 34–43, 57–60, Leonine text from the Corpus Thomisticum (`tools/transcription/aquinas_sources.py`, 1,575 segments, one per objection, sed contra, response and reply).
- Divergences from Aquinas (`layers/divergences.json`, `tools/transcription/suarez_div.py`): 24 places where Suárez answers a question of the *Summa* differently (7 diverges, 17 partly; severity 3: 2). Claude Sonnet screened 243 units against the articles they cite or share wording with; Claude Opus read the 41 it flagged and kept 24.
- Glosses (`layers/glosses.json`): the one Greek word, νομον (I.1.9).
- Incoming links: Carmichael's observations on *De officio* I.2 (1724) cite II.15 and II.16; the rows are in `editions/carmichael-supplementa-1724/passes/suarez-de-legibus-1612.json`. Grotius 1646 cites III.10 and III.18, outside the selections.
- English layer and translation flags: not yet (the OLL PDF of *Selections from Three Works*).

## 1.0 (2026-12-18)

First version. Built by `tools/transcription/suarez_data.py LEG12` and `tools/convert_suarez_de_legibus_1612.py` (shared code in `tools/suarez_convert.py`).

- Base: the first edition (Coimbra: Diego Gomez de Loureyro, 1612), Boston College copy (archive.org tractatusdelegib00suar). The parts Liberty Fund prints (`provenance/PLAN.md`).
- Transcription: 304 pages read from quarter-page images by Claude Sonnet; Claude Opus read 45 of them again (the pages with the most suspect words) and made 319 corrections and replaced 25 margins (`texts/suarez-de-legibus-1612/README.md`).
- Units: the title page (Tit), the dedication (Ded.1, one paragraph in the print), the Prooemium (Pro.1–7), the introductions of Books I, II, III and VII (I.0.n ...), and the numbered paragraphs (I.1.1 ... VII.20.n). 812 units, median 1,354 characters, longest 8,225 (the dedication). The text of omitted chapters on the pages where a kept chapter begins or ends is left out.
- Renumbered §§ (43 units): I.5.24 (printed 34); I.9.9–20 (8 and 10 printed twice); II.6.14–24 (printed 4–9, 11–15); II.15.6 (printed 7); VII.8.13–15 (printed 14, 15, 51); VII.16.8–15 (7 printed twice); VII.18.22–24 (printed 23–25; 25 printed twice). Unnumbered paragraphs given the missing number: II.5.6, VII.3.4, VII.8.2–3. The first § of VII.8 was transcribed "11"; the print has "1.".
- Pages 779, 786 and 806 are printed "77", "86" and "804"; the edition gives the true numbers.
- Reading text: long s as s; line-end hyphens joined; a word the print breaks at a line end without a hyphen is joined where the whole is a word of the three transcriptions and a part is not, or where both parts are words, the whole occurs three times and the two never stand side by side within a line (1,413 joins); a space after commas, colons and semicolons; tildes, accents, ligatures, e caudata, q́ and "q;" as printed.
- The §§ of a chapter are numbered in order, as Carnegie numbers them ("The Latin text incorrectly has '34'"). Where the print's number differs, or the print leaves the paragraph unnumbered, the unit's margin opens with "[printed § n]" or "[printed without number]".
- English layer: not yet. It waits for the Online Library of Liberty PDF of *Selections from Three Works* (OLL answers 403 to this session).
