# Changelog: heineccius-elementa-1738

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.5 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 44 rows labelled citation, in 39 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Seneca 9; Cicero 6; the Digest 6 (a new table); Pufendorf, *De jure naturae et gentium* (1688) 4; Grotius, *De iure belli ac pacis* (1646) 4; Tacitus 3 (a new table); the Codex 3 (a new table); Marcus Aurelius, *The Meditations, tr. Hutcheson and Moor* (1742) 2 (a new table); Pufendorf, *De officio* (1673) 2; the Institutes 2 (a new table); Caesar 2 (a new table); Cumberland, *De legibus naturae* (1672) 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Marcus Aurelius (Au), Cumberland (Cu), Roman law (R), Tacitus and Caesar (A).

## 1.4 (2026-12-29)

- Reuse against Pufendorf, *De iure naturae et gentium*, in the Latin of 1688 (`pufendorf-de-jure-naturae-1688`, version 1.3): a new table of 151 rows (63 match, 88 possible).
  - Shared word runs gave 196 candidates (`tools/transcription/hei_shared.py --src DJN`). 16 share only a citation of Roman law and were dropped by script. Claude Sonnet read the other 180 (`tools/transcription/LEAN_CHECK_PROMPT_HEI_DJN.md`): 30 kept (verbatim 20, close paraphrase 5, loose paraphrase 5), 88 weak, 62 dropped (`tools/transcription/hei_merge.py --src DJN`). The weak rows are lines of a third author that both quote, a poet, a historian or a Roman law: status possible, label commonplace.
  - 33 citation rows (step C, below).
  - 28 of Heineccius's 31 mentions of *De iure naturae et gentium* now have a row against it in the same §.
- Citation rows (step C): Heineccius's citations of a place, to the §, in Grotius, *De officio* and *De iure naturae et gentium* that no shared-wording row covers. Claude Sonnet read each against the cited § (`tools/transcription/hei_cite.py`, `LEAN_CITE_PROMPT_HEI.md`). Of 87, 78 hold the point and 9 do not (a wrong number, or the point outside the § as given). 5 stand on the same § as a kept row and are left out: 73 rows. Grotius 39, *De iure naturae et gentium* 33, *De officio* 1. The Grotius table has 86 rows (47 before), the *De officio* table 16 (15).
- The 1684 additions: 21 of the shared-wording rows stand on passages that Lund 1672 lacks (the 1684 changes layer of `pufendorf-de-jure-naturae-1688`), and 1 touches one (`tools/transcription/hei_djn1684.py`). Four are kept rows: Pufendorf's Latin versions of Theocritus (I.181, DNG II.5.3), Diphilus (I.216, III.3.4), Arrian (I.272, I.7.9) and Isocrates (II.148, VII.9.4). Heineccius read the enlarged text of 1684 or a later print. The rows carry no mark, since the *Elementa* is later than 1684.
- Divergences: the 13 items against Barbeyrac's French (PUF34) are replaced by 15 against the Latin of 1688 (diverges 7, partly 8; severity 3: 6, 2: 9). The pairs: the 103 §§ that cite a section of *De iure naturae et gentium* or share its wording, 110 pairs. Claude Sonnet screened them and flagged 19. Claude Opus read the 19 and rejected 4 (`tools/transcription/hei_div.py --djn`, `LEAN_DIV_SCREEN_PROMPT_HEI_DJN.md`, `LEAN_DIV_VERIFY_PROMPT_HEI_DJN.md`). 11 of the 13 old §§ have an item again; II.31 was rejected, and II.203 was not flagged. New: I.218, I.323, II.40, II.217. The layer has 49 items (Grotius 26, *De iure naturae et gentium* 15, *De officio* 8).
- Text: Claude Opus read the six marks of doubt and the 16 Greek passages whose glosses called the Greek corrupt on crops of the Getty and Naples copies (`tools/transcription/hei_crops.py`, `GREEK_DOUBT_PROMPT_HEI.md`). 14 corrections (`tools/transcription/fix_hei38.py`, FIXES):
  - The marks: scan 37 "eius"; scan 147 "ſaeuiunt: non" and "inferunt", under the ink blot of the Getty copy (the Naples copy is clean); scan 198 the Hebrew "שבועות" (Shevuot; at this resolution the print could also read שבעות); scan 313 "η"; scan 418 "conueniant". No mark of doubt remains.
  - Greek, transcription errors: I.100 ρ for the symbol ϱ; I.116 "ἅς", "ὅς" and "φύσιν"; I.238 "τοὺς σφό-" for "τὰς σφό-", and "δρα," at the foot of p. 189 is the catchword, no longer in the text ("τοὺς σφόδρα, εὐσεβεστάτους"); I.257 "πολυθρύλλητον"; I.357 "προτιμήσεως"; II.129 "Ὁ͂ιος".
  - Misprints of 1738, kept as printed: 11 passages (I.35 only in the Getty copy). In I.293 the images do not settle "φερῶν" or "φερεῖν".
  - The 16 glosses' notes say what the images show (`tools/transcription/hei_greek.py`). `provenance/open.json` lists the 11 misprints and no mark of doubt.
- The spans of 6 glosses and the Latin sentence spans of the English of I.2 were carried over the corrected text (`tools/transcription/hei_migrate.py`). No reuse row stands on a corrected place.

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
