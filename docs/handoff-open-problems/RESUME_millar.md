# Resume note: J07 and J22 (Millar), 2026-12-24

Jobs J07 (millar-ranks-1806: 14.1 the 1779 layer, 14.4 the note marks) and J22 (millar-historical-view-1803: 13.1 the 1787 and 1790 readings, 13.6 pages). The work stopped after round 2 was prepared. Nothing in editions/ has changed yet. Both editions are still at 1.0 (changed 2026-12-22).

## Done

- Round 1 readings, all in:
  - work/millar_ranks/r79/out/: 239 places in 1779, Claude Sonnet.
  - work/millar_ranks/marks/out/: m00 to m05 (235 note marks, Claude Sonnet) and opus.json (the 11 units with two notes under one mark, Claude Opus).
  - work/millar_view/early/out/: 581 places in 1787 and 1790, Claude Sonnet.
  - work/millar_view/pages13/out/pages.json: 18 pages, Claude Opus.
- The caption-line fix. archive.org's djvu OCR marks many note lines `<LINE x-struct="caption">`. tools/transcription/mil_collate.py and mhv_slipcheck.py matched only `<LINE>`. Both now match `<LINE[^>]*>`. `Witness(..., notes=False)` keeps the old reading, for reference only.
- The recollation with the fix:
  - Ranks: 1779 text share 0.937 to 0.981; notes 0.757 to 0.864.
  - Historical View: 1787 notes 0.831 to 0.981.
  - New places are in work/millar_ranks/r79n/ and work/millar_view/earlyn/.
  - Round 1 readings are kept where the place is the same (unit, part, offsets, words, context) and the reader found the stretch on a right crop.
  - Places flagged by the readers (wrong passage, cut crop, a print missing) are read again. They get new crops (five words of context; for Ranks, 1779 lines matched from 1781 where 1779 is not aligned) and whole page images.
- Marks: first readings agree with the rule in 221 of 235, and Claude Opus agrees with Claude Sonnet on all 42 of its notes. 14 marks are open: 11 crops were wrong or cut, and 3 single notes are read as † where the rule sets * (C2.2.10#0 p. 134, C4.2.32#0 p. 216, C6.3.10#0 p. 266).
- 13.6, settled by the reading of work/millar_view/pages13/out/pages.json:
  - BSB vol. II leaf 270 prints p. 263 and leaf 489 prints p. 482. The placement between neighbours is right.
  - Contents page starts, as words of the edition's contents text:
    - vol. I: p. xi, leaf 10. p. xii, leaf 11, begins at "SECT. 2. The Establishment of Christianity in Britain".
    - vol. II: p. v, leaf 4. p. vi, leaf 5, begins at "SECT. 1. The Introduction of the Representatives of Counties". p. vii, leaf 6, begins at "CHAP. IX. Of Henry the Seventh". Leaf 7 is blank, so there is no break for p. viii.
    - vol. III: p. iii, leaf 4. p. iv, leaf 5, begins inside an entry at "Commerce and Manufactures—Institutions for National Defence".
    - vol. IV: p. iii, leaf 2. p. iv, leaf 3, begins inside a word: "contri-|buted to the Extension and Diffusion of Knowledge".
  - Leaves III 6 and IV 4 are p. 1 of the text. The Cn4 unit ends with "BOOK II", which the contents page does not print; it is the head of p. 1. This is a slip of the XML, to be dropped in mhv_data.py.
- h8209: the text has "herished" (II.8.27). Both 1803 OCRs read it, so it is a misprint of the base and stays. 1787 and 1790 read "cherished".

## Round 2: ready, not yet run

One jobs file: /home/user/NaturalLawEditions/work/millar_ranks/jobs_round2.json. It has 12 agents.

| agent | model | job | items | prompt |
|---|---|---|---|---|
| 1 | Claude Sonnet | Ranks 1779, read new and flagged places (r79n/in/b00) | 25 | READ79_PROMPT_MRO.md |
| 2-4 | Claude Opus | Ranks 1779, check of round 1 (r79n/check_in/c00-c02) | 93 | CHECK79_PROMPT_MRO.md |
| 5 | Claude Opus | Ranks marks, the 14 open marks, all notes of their 13 pages (marks/round2/in/opus2) | 27 notes | MARKS_PROMPT_MRO.md |
| 6-8 | Claude Sonnet | Historical View 1787 and 1790, read new and flagged places (earlyn/in/b00-b02) | 102 | READ_EARLY_PROMPT_MHV.md |
| 9-12 | Claude Opus | Historical View, check of round 1 (earlyn/check_in/c00-c03) | 152 | CHECK_EARLY_PROMPT_MHV.md |

Outputs go to r79n/out, r79n/check_out, marks/round2/out, earlyn/out and earlyn/check_out. Each entry of the jobs file gives the prompt line with absolute paths.

What the round 1 checks cover:
- Ranks: every reading whose words at the place differ from the films' OCR (incl. r128 and r163, corrected from their readers' own reports), 63 in full, plus 30 of the 158 that the OCR confirms.
- Historical View, 82 readings in full: each gives a print other words than the text where that print's OCR does not have them, or reads the text where both early prints' OCR agree on other words. Then two samples: 40 of the 212 that read the text where one print's OCR alone differs, and 30 of the 209 that the OCR confirms.
- If a sample shows errors, check the rest of its group.

## Next

1. Run round 2 (jobs_round2.json).
2. Round 3, Claude Opus: check the round 2 Sonnet reads (25 Ranks, 102 Historical View). This is not built yet. Add a `round3` command to mro_r79.py and mhv_early.py on the pattern of the round 1 check: items from r79n/cands.json and earlyn/cands.json with their round 2 readings, CHECK79 and CHECK_EARLY prompts.
3. Write the apply steps (not written yet):
   - mro_r79.py `write`. Build editions/millar-ranks-1806/layers/edition-1779.json, a variants layer (docs/FORMAT.md). Take each place's 1779 words with mil_collate.place_tokens on the final reading (round 1 kept or corrected by the check; round 2 read, checked in round 3). Where they differ from the text, write a "replace" (at, passage, otherPassage) or a "lacks" (content). Where 1779 has words more, use otherReadings at the offset. Take otherPages from the 1779 page numbers (Witness.page_numbers on the leaf), otherLink from LINK79. Give the variant the reader's spelling, with | removed and a divided word joined. Round 1 places not met again ("round 1 only") count too. Add the layer entry in tools/convert_millar_ranks.py (as the glosses entry is added).
   - mhv_early.py `write`. The same, for editions/millar-historical-view-1803/layers/editions-1787-1790.json, with two other readings per place (1787 and 1790). Add the entry in the Historical View converter.
   - mro_marks.py `apply`. Write MARKS_READ (unit#note to mark) into mro_data.py from the readings: round 1 where Claude Sonnet's anchor and note agree, round 2 (Claude Opus) for the 14 open marks. mro_data.py then uses MARKS_READ before the rule. The 3 single † notes may mean the data puts an anchor on the wrong page; check the page assignment in round 2's answer before writing.
   - mhv_data.py: set CN_PB from the contents starts above. Insert ('pb', (vol, printed)) at those words of the contents paragraphs, with leaf_of = the first contents leaf + offset. Drop the trailing "BOOK II" of Cn4. Note pp. 263 and 482 as seen on the images.
4. Rebuild, by each edition's provenance/PLAN.md:
   - Ranks: `python3 -I tools/transcription/mro_data.py work/millar_ranks`, `python3 tools/convert_millar_ranks.py work/millar_ranks/data.json`, `python3 -I tools/transcription/mro_reuse.py --write`, `python3 -I tools/transcription/mro_edition.py work/millar_ranks/data.json`, convert_millar_ranks.py again, the glosses steps, `python3 -I tools/transcription/mro_layers_check.py`.
   - Historical View: the same order with mhv_data.py and work/millar_view.
   - The converters rewrite the shared catalogue.json (update_catalogue). Other agents also change it.
5. For each edition: edition.json 1.0 to 1.1, changed 2026-12-24; a CHANGELOG.md entry at the top; provenance/PLAN.md updated.
6. Checks:
   - `node tools/check_edition.js millar-ranks-1806 work/millar_ranks/data.json http://localhost:8000/`
   - `node tools/check_edition.js millar-historical-view-1803 work/millar_view/data.json http://localhost:8000/`
   - `node tools/check_links.js http://localhost:8000/`
7. Give replacement lines for docs/OPEN_PROBLEMS.md 13.1, 13.6, 14.1 and 14.4. Do not edit that file.

## Commands to rebuild the batches (all from the repository root)

- `python3 -I tools/transcription/mro_r79.py cands`: round 1 (r79/). Do not rerun it: it overwrites the round 1 inputs.
- `python3 -I tools/transcription/mro_r79.py round2`: r79n/ (cands.json, in, check_in, jobs.json).
- `python3 -I tools/transcription/mro_marks.py round2`: marks/round2/.
- `python3 -I tools/transcription/mhv_early.py round2`: work/millar_view/earlyn/.
- Then merge the three jobs.json files into work/millar_ranks/jobs_round2.json, in the order r79n, marks/round2, earlyn.

## Files

- Changed:
  - tools/transcription/mro_data.py: writes "note anchors" into the report; data.json is unchanged.
  - tools/transcription/mhv_slipcheck.py: the caption-line regex.
- Added (all in tools/transcription/):
  - scripts: mil_collate.py, mro_r79.py, mro_marks.py, mhv_early.py, mhv_pages.py;
  - prompts: READ79_PROMPT_MRO.md, CHECK79_PROMPT_MRO.md, MARKS_PROMPT_MRO.md, READ_EARLY_PROMPT_MHV.md, CHECK_EARLY_PROMPT_MHV.md, PAGES_PROMPT_MHV.md.
- Work folders (ignored by git):
  - work/millar_ranks/: r79/, r79n/, marks/ (with round2/), img79/, img81/, img06/.
  - work/millar_view/: early/, earlyn/, pages13/, img87/, img90/.
