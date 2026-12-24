# Changelog: heineccius-elementa-1738

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-24)

- Cross-references: Heineccius's references to his own §§ are links (`xr` in `text.json`): 1,031 references, 842 in the text and 189 in the notes, 1,030 linked. They cite the § numerals of the print, which run off the place in 241 §§; the units number by place. A numeral resolves by its run (a lone misprint inside a run takes the run's number); where a numeral could mean two §§, the statement number after it decides, if it stands in one of them. 286 links go to a § whose place differs from the numeral cited. One reference stays unlinked: II.203, note, "( §. CCXXXXV.)": no § of Liber II prints or takes the numeral. One goes to the other book: II.13 "(§. CCCLXXXII, 217.)" to I.382. 55 statement numbers do not stand in the target § (`tools/transcription/hei38_data.py`).
- Each § lists the §§ that cite it ("cited at").
- The concordance of the printed numerals: `provenance/numerals.json` (648 §§, and the 61 references that are unlinked, ambiguous, in the other book or with a statement number not found). The text is unchanged.

## 1.2 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 115 flags read, 77 kept, 21 revised (type 8, severity 9, note only 4), 17 dropped (adequate 17). The layer had 115 flags and has 98.

## 1.1 (2026-12-09)

- Reuse tables, Latin against Latin: 132 rows (106 match, 26 possible). Grotius, *De iure belli ac pacis* 1646: 47 rows (28 match; 19 possible, where both quote the same third author). Pufendorf, *De officio* 1673: 15 rows. Cicero: 41. Seneca: 29. The Grotius and Pufendorf rows name the unit of that edition. Shared word runs gave 166 candidates; stems near the citations no run covers gave 10 more (`tools/transcription/hei_shared.py`). Claude Sonnet read 148 of them (every short row, every Grotius or Pufendorf row under twelve matched words, 40 others) and dropped 44: stock phrases, bare legal citations, titles (`tools/transcription/hei_merge.py`). 92 of Heineccius's 231 mentions of Grotius, Pufendorf, Cicero or Seneca have a row in the same §. 54 mention Pufendorf; 31 of these cite *De iure naturae et gentium*, which the collection holds only in Barbeyrac's French.
- Divergences: 47 in 41 §§ (diverges 29, partly 18; severity 3: 17, 2: 25, 1: 5). Grotius 26, Pufendorf's *De iure naturae et gentium* (Barbeyrac's French) 13, *De officio* 8. The pairs: the §§ that cite a section of these works or reuse it. Claude Sonnet screened 158 pairs; Claude Opus read the 55 it flagged and rejected 8 (`tools/transcription/hei_div.py`).
- Translation flags: 115 in 107 units (shift 32, terminology 30, mistranslation 26, addition 11, omission 10, false friend 6), read by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_HEI.md`).
- Glosses: English for 376 Greek passages in the text and the notes (`tools/transcription/jbp_gloss.py --ed heineccius-elementa-1738`), Claude Sonnet. 172 name their source where Heineccius names it. 84 carry a note; 16 of these say the Greek is corrupt, in the print or in the transcription (`provenance/open.json`).

## 1.0 (2026-12-09)

First version. Built by `tools/transcription/hei38_data.py` and `tools/convert_heineccius_elementa_1738.py`.

- Base: Halle: Orphanotropheum 1738, the first edition, the text Turnbull translated in 1741; the Getty Research Institute copy (Internet Archive scan, archive.org gottlheineccii00hein). Pp. 190–191, missing from it, come from the Naples copy (Google scan, archive.org bub_gb_QeiUgZDCT_4C). Later Halle editions and the *Opera* were the other candidates (`provenance/PLAN.md`).
- Transcription: 610 scans read from the images by Claude Sonnet; Claude Opus read 338 pages again against the images and made 1,044 corrections (`texts/heineccius-elementa-1738/README.md`).
- Units: the dedication (Ded); the preface as one unit (Praef.1; the print has no paragraph indents); Libri I–II by § (I.104 = Liber I, § 104; the §§ run through each book): 417 and 231 §§, in 15 and 10 chapters. The § number of the id is the § by place in its book, as in the English of 1741. 241 §§ print another numeral; the numeral stays at the head of the text (the list: `texts/heineccius-elementa-1738/README.md`).
- The marginal summaries stand as the margin of their § (648). Notes of a §: Heineccius's notes (532, mark *).
- Each page carries its scan; the page links open it on archive.org. A unit lists every page its text or its notes reach.
- English: *A Methodical System of Universal Law* (London 1741), George Turnbull's translation, edited by Thomas Ahnert and Peter Schröder (Liberty Fund, 2008), aligned by sentence within each § (648 units, 1,224 groups, 804 one to one). The dedication and the preface have no English: Turnbull's are his own. Turnbull's notes, remarks, supplements and discourse and the editors' apparatus are left out.
- Not yet: reuse tables, divergences, translation flags, glosses.
