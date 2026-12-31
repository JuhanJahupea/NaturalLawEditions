# Changelog: kames-sketches-1788

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-31)

- Removed: 2 citation rows of 1.3 whose place an S row of the same table already holds (row 9117 in I6.31, Caesar 6 19, held by row 7500; row 9119 in II1.17, Caesar 6 23, held by row 7501). The rule of 1.3 leaves such a citation out; its check missed these because the S rows write the locus another way ("6.19" for "6 19").

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 22 rows labelled citation, in 22 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Kames, *Elements of Criticism* (1785) 15; Tacitus 4; Caesar 2; Grotius, *De iure belli ac pacis* (1646) 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Grotius (G).

## 1.2 (2026-12-30)

- Harris's items: Claude Opus read on whole pages of the Edinburgh prints of 1774 and 1778 (the ECCO films) the 29 items that the screen of the OCR did not confirm; five were read again on further pages of 1778. What the pages show is added to content ("Read on the page images", HREAD in `ksk_data.py`). Harris's note stays as he wrote it.
  - At 24 the pages agree with Harris's type, some with more: where a passage moved (the Caribbeans, from Sketch III.2 in 1774 to Sketch I.5 in 1778: I5~13, III2~16.1), or the earlier words of 1774.
  - At 5 they do not, or not in full. I7~1 is in 1774 (p. 332) and moved in 1778. II1~2 was added in 1788, not 1778. II8~8 is in 1774 and 1778. Of II1~17 only the sentences on Bentivoglio are new in 1788. Of I6~11 only the first part is new in 1778.
  - Harris's quotations of 1774 differ from the print at II1~11 ("man", "member of a social state"), III3~34 ("persecution", not "perfection"), I6~9 ("but a few hands"). II11~1 is on vol. II pp. 60-61 of 1774, not 62-63.
- Links of Harris's readings of 1774: archive.org's page numbers of the ECCO film of vol. I are two leaves short on pp. 93-213. The leaf now comes from the page heads of the OCR where they lie within four leaves. Six links move two leaves: pp. 93, 169, 180, 190, 206, 213 (I4~3, I6~1, I6~3, I6~5, I6~8, I6~9).
- Sample of the collation: Claude Opus read 50 items on the page images of the Edinburgh print of 1774 (the ECCO film); one was read in a second round on the whole page. At all 50 the words are as the keyed text: error 0 of 50. At 3 (6%) the Dublin reprint, the keyed text, has other stops or spelling: commas (c74.2247, c74.1072) and "though" for "tho'" (c74.3078). The collation does not list stops or spelling.
- Long s and f: Claude Sonnet and Claude Opus read the 269 words of the screen in both 1788 copies; the five that neither could see were read again by Claude Opus on whole pages. All 269 read as the XML. No change.
- The two 1788 copies: Claude Opus read the 46 places of the screen; two were read again on whole pages. The copies are the same at all 46. No change.
- Vol. II p. 439 and vol. IV p. 446, placed between their neighbours, were read on the page images (the John Carter Brown copy). P. 439 has one line of text ("The encouragement given to foreign") and the end of a note; p. 446 is the blank verso after p. 445. The links stand.
- Not compared: the 731 items the OCR of 1778 does not decide were not read.
- The text does not change. No unit id is retired.

## 1.1 (2026-12-24)

- Variants layer: a collation of the keyed text of 1774 (the Dublin reprint, ECCO-TCP K059867.001-.004) with 1788, unit by unit (`tools/transcription/kames_collate.py ksk`). Each difference was looked up in the OCR of two copies of the Edinburgh print of 1774 (the ECCO film and the Wellcome copy); 455 that are readings of the Dublin reprint only are left out. 3901 items, c74.0001 to c74.3901, beside Harris's 290: 2640 changed, 862 dropped, 335 added, 50 notes added, 14 notes dropped. 18 are not placed. Each is dated by the OCR of 1778 (the ECCO film): 2946 in 1778, 224 in 1788 (1778 reads as 1774), 731 after 1774 (the OCR does not decide). Not listed: differences of spelling or word division only (902), and 330 places inside a passage that one of Harris's notes reports.
- Harris's notes: the three statements the patterns did not read are read by hand. I1~1 gives the titles of 1774 and of 1778. A new item, I5~1, gives the order of Sketches V and VI in 1774. The stages of religion (III3~5, III3~7, III3~8, III3~10) are placed on the word of 1788, with the number 1774 gives. 290 items; 9 are not placed (titles and order of 1774).
- The text does not change. No unit id is retired.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/ksk_data.py`, `ksk_edition.py` and `tools/convert_kames_sketches.py`.

- Base: Edinburgh 1788, the third edition, published after Kames's death with his last additions and corrections, in James A. Harris's text as Liberty Fund prints it (2007), from the Online Library of Liberty XML (titles 2032, 2033, 2034). Harris's introduction, notes, double square brackets, bibliography and index are left out. Kames's notes are kept. The single square brackets of 1788 (the editor's translations of the quotations) are kept.
- Page breaks: 1744, with the pages of 1788 and links to the John Carter Brown Library copy on archive.org. The four title pages are in the text.
- QC: the text against the OCR of two copies of 1788 (the John Carter Brown Library copy and the ECCO film), word by word (`tools/transcription/ksk_qc.py`). 126 places where both copies agree against the text were read with 1774 (ECCO-TCP). A vocabulary screen (`ksk_slips.py`): 107 candidates read. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus): 158 proposals, each read in the OCR of both copies of 1788 and, where the OCR is in doubt, in the page images; 35 accepted. 66 slips corrected in all (`provenance/PLAN.md`). Kames's quotations in Latin, French and Italian keep the spelling of 1788. A space before a note reference followed by punctuation is dropped (355).
- Units: the prefaces, the contents and the introduction; the Preliminary Discourse; Books I-III by sketch; Book I Sketch IV and Book II Sketch VIII by section; Book III by chapter, part and section; Reid's account of Aristotle's logic by chapter and section; the Appendix of three sketches concerning Scotland. A paragraph under 300 characters joins the next. 1421 units; 735 notes.
- Variants layer `editions`: Harris's notes on the changes between 1774, 1778 and 1788. 289 items: passages added in 1778 (190) and in 1788 (42), readings of 1774 and 1778 dropped or rewritten, titles and order of 1774. A reading of 1774 links to its page in the ECCO film of 1774. Harris's quotations of 1774 agree with the keyed text of the Dublin reprint (ECCO-TCP) in 0.92 to 1.00 of their words.
- Reuse (`tools/transcription/ksk_reuse.py`): 478 candidates read; 76 rows kept. Latin quotations: Cicero 6, Justinian's Digest 3 and Code 2, Tacitus's Germania 8, Caesar's Gallic War 3. Kames's own books: the Essays 29, the Elements of Criticism 14, the Historical Law-Tracts 11. Rerun on the corrected text and on the final texts of the Elements and the Law-Tracts: 812 candidates, the same 76 rows.
- Glosses: 159 English translations of the Latin (138), French (20) and Italian (1) in the text and the notes (Claude Sonnet). The passages were found by script (`tools/transcription/ksk_gloss.py`), 15 set by hand, and placed on the corrected text by `ksk_glossfix.py`.
- No divergences and no English layer: the text is English.
