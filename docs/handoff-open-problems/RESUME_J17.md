# J17 resume note (Cumberland: doubts, Maxwell, alignment, mentions, divergences), 2026-12-24

Stopped at the user's request before the reader rounds. Brief: `/tmp/claude-0/s/998259627692/scratchpad/brief_j17.md` (scratch; the items are 32.3, 32.4, 32.5, 32.7, 32.8, 32.9, 32.10 of `docs/OPEN_PROBLEMS.md`). Run all commands from `/home/user/NaturalLawEditions`.

## Done (in the working tree, not committed)

- 32.5 alignment: `tools/transcription/en_align_cum.py` has `MOVES` (seven places where Maxwell begins a § elsewhere than the Latin) and `HAND` (II.24, V.20, V.51, V.56, V.58, VI.6, VI.7, VIII.11 aligned group by group). It keeps every flag: unchanged pairs keep theirs, others move to the pair that holds both phrases. Groups 2,869 → 2,883; one to one 2,125 → 2,200; Latin only 50 → 12; English only 36 → 20. 65 flags, all kept.
- Maxwell transcription: `tools/transcription/fix_max27.py` drops a catchword the reader also set at the end of the last body line (23 pages, checked on the archive.org hOCR) and reads scan 352 "briskness". Then `export_tr.py`. This also settles the 352/353 "Spirits." check.
- 32.9: `tools/transcription/cum44_map.py` places rows 1113 (II.18) and 1149 (V.18); 1120 is Barbeyrac's note (r) on V.21 and has no Latin. Applied with `python3 tools/link_editions.py --to cumberland-barbeyrac-1744`.
- Versions: Cumberland 1.3, Burlamaqui 1747 1.18. Both have CHANGELOG entries. Cumberland's PLAN.md and the transcription README are updated.
- `tools/transcription/cum_crops.py` is new and tested on two places. It cuts line crops from full-resolution archive.org images, finding the line by the archive.org OCR. The hOCR page is the scandata leaf. The page image `page/n<i>.jpg` is the i-th access leaf, mapped through scandata.
- Downloads (new folders under work/): `work/cum_hires/{max27_hocr,eebo_hocr,cum72m_djvu,scandata,MAX27,CUM72}/` and `work/cum44_dl/<id>/djvu.txt` (five 1744 scans; `traitphilosophi00cumbgoog` is CUM44).

## Ready jobs file

- `work/open_problems/j17/jobs_flags.json`: 1 agent, Claude Sonnet. It reads the 106 realigned pairs of 13 units, batch `work/cum_flags3/in/t000.json`, prompt `tools/transcription/TRANSLATE_CHECK_PROMPT_CUM.md`. The pair list is `work/open_problems/j17/flag_pairs.json`. Two new pairs that already hold a kept flag (VIII.11 k5, IX.10 k7) are left out so the merge keeps their flags.
- After the reader: `python3 tools/transcription/en_flags.py merge editions/cumberland-de-legibus-1672/layers/english.json work/cum_flags3`. Only the pairs in the batch are replaced; other flags stay.
- Then the new flags need a Claude Opus second reading, so the layer stays uniform. `flags_second.py` refuses an edition that already has `work/flags2/cumberland-de-legibus-1672/summary.json`, and its merge --write writes CHANGELOG and PLAN itself. Use a fresh root (`--root work/flags2_j17`) and write the version step by hand, or add an option there (a shared tool: ask first).

## Next, not yet prepared

1. Crops, Claude Opus (32.3, 32.4, 32.10).
   - Write `work/open_problems/j17/places.json` from `editions/cumberland-de-legibus-1672/provenance/open.json`, one place for each mark:
     - `vol`, `scan` and `anchor`: the context without the mark, with `before`/`after` 1–2.
     - Second copies: the Michigan copy (`"vol": "CUM72M", "find": [words], "near": scan - 5`) for CUM72 200, 322, 428 and 458. The EEBO film (`"vol": "EEBO", "find": [...]`) for Michigan 52 and for the Greek.
     - The Greek: II.24 "ὁ πάνυ" (CUM72 scan 176, line "Williſius ὁ πάνυ") and V.13 Plutarch (CUM72 scan 246, lines 8–9).
     - MAX27 363 has damaged or blank top lines: use `"box": [0, 0.3]`.
   - Run `python3 -I tools/transcription/cum_crops.py work/open_problems/j17/places.json work/open_problems/j17/crops`. Look at a few crops before sending them.
   - Maxwell scans 331–332 (32.4) need whole pages: `tools/transcription/halves.py` on the full-resolution images. Use `page/n<i>.jpg`, with i from the scandata map in `cum_crops.py` (for MAX27, i = scan - 1 below leaf 728). Give them a separate agent in case of a content filter.
   - Prompt file to write: `tools/transcription/DOUBT_CHECK_PROMPT_CUM.md`. For each crop the reader gives the reading, or "illegible" with a reason. The Greek gets a reading and whether the print is corrupt.
   - Apply: record readings in `texts/cumberland-de-legibus-1672/README.md` and in the open list. A misprint of the base stays as printed; a transcription slip is fixed by a FIXES line in `fix_cum72.py` / `fix_max27.py`, then `export_tr.py`, then the rebuild below.
2. Citation rows, Claude Sonnet (32.7).
   - The 14 mentions without a row are in `work/cum_reuse/gold.json` (6 of the 20 have a row).
   - Candidates by script: for Grotius, the units of the cited chapter in `editions/grotius-de-jure-belli-1646/text.json`; for Cicero and Seneca, segments of `work/latlib/segments.json` by keyword (V.18 Seneca Ep. 71.2; V.35 De legibus 1; V.41 De natura deorum 1, Posidonius; V.2 De officiis 3).
   - Rows: label "citation", step "C", as in `editions/hutcheson-passions-1728/passes/grotius-de-jure-belli-1646.json`.
   - Merge: add step C to `tools/transcription/cum_merge.py`. First check that `python3 tools/transcription/cum_merge.py work/cum_reuse write work/cum_reuse/check 2026-12-10 --write` reproduces the current passes.
3. Divergence screen of all §§, Claude Sonnet then Claude Opus (32.8).
   - Add an option to `tools/transcription/cum_div.py screen` that gives every unit with English its best Grotius section, skipping the pairs in `work/cum_div/screen`. Output to `work/cum_div/screen2` (about 160 items, batches of 8).
   - Then `cum_div.py verify` over both screen dirs, and `cum_div.py write <verify dirs> <date> --write`.
4. Rebuild and release (version 1.4):
   - `python3 tools/transcription/cum72_data.py work/cum/data.json`
   - `python3 tools/convert_cumberland_de_legibus_1672.py work/cum/data.json`
   - `python3 tools/transcription/en_align_cum.py editions/cumberland-de-legibus-1672/text.json`
   - `python3 tools/transcription/jbp_open.py cumberland-de-legibus-1672` (set its version and date, and its note that neither list has been read again)
   - edition.json, CHANGELOG.md, provenance/PLAN.md (costs).
   - Checks: `node tools/check_edition.js cumberland-de-legibus-1672 work/cum/data.json http://localhost:8000/` and `node tools/check_links.js http://localhost:8000/`.

## Scratch backups (may be cleared)

`/tmp/claude-0/s/998259627692/scratchpad/j17/`:
- `english.orig.json`: the 1.2 layer; also `git show HEAD:editions/cumberland-de-legibus-1672/layers/english.json`, saved as `work/open_problems/j17/english_1.2.json`.
- `tr_max27_before/`: the MAX27 page files before the catchword fix.
- `MAX27.before.json`
- `bur_cum44.before.json`

## Update 2026-12-28

Cumberland 1.3 is merged (PR #110). Since then:

- The flags of the 106 realigned pairs are merged into `layers/english.json`.
  - Claude Sonnet read them (`work/cum_flags3/out/t000.json`). Its first flag had sid "II.12" for "II.24", patched before the merge. The reader's own file is kept as `work/cum_flags3/t000.reader.json`.
  - 11 flags were added, in II.24, V.20, V.51, V.56 (4) and IX.1 (4). None was lost. The layer has 76 flags.
  - The change is in the working tree, with no version step. It waits for the second reading below. Version 1.4 comes after it.
- Ready jobs:
  - `work/open_problems/j17/jobs_flags2.json`: Claude Opus, 1 agent, the 11 new flags (`work/flags2_j17/cumberland-de-legibus-1672/in/b000.json`; built by a driver around `flags_second.py` functions that keeps only the flags not in the 1.3 layer).
    - Merge: `python3 tools/transcription/flags_second.py merge --ed cumberland-de-legibus-1672 --root work/flags2_j17` shows the counts.
    - `--write` would bump the version and write CHANGELOG and PLAN entries of its own, and add a second "Second reading" sentence to the description. So apply with care: use --write, then fix the description sentence in `en_align_cum.py` (it should give both rounds) and merge the CHANGELOG entry into the 1.4 entry. Or apply the verdicts by hand from the merge's summary.
  - `work/open_problems/j17/jobs_crops.json`: Claude Opus, 3 agents. Prompt `tools/transcription/DOUBT_CHECK_PROMPT_CUM.md`. Items built by `tools/transcription/cum_doubt_batch.py` (places, then `cum_crops.py`, then items) in `work/open_problems/j17/doubt/`.
    - A: 7 items, 14 crops (Latin marks on two copies; the Greek of II.24 and V.13).
    - B: 27 items, 27 crops (Maxwell's 35 marks).
    - C: Maxwell scans 331-332 against the transcription, 4 half-page crops.
    - Outputs: `out_A.json`, `out_B.json`, `out_C.json` there.
  - `work/open_problems/j17/jobs_cite.json`: Claude Sonnet, 1 agent, 16 mentions. Two of the 20 that the gold set marks uncovered (V.18 Seneca, V.41) have a row elsewhere in the §; the item says so.
    - `python3 tools/transcription/cum_cite.py merge work/cum_cite` writes `work/cum_reuse/rows_C.json`. Then cum_merge.py must take step C rows into the passes (not written yet; add a "C" step description).
  - `work/open_problems/j17/jobs_div_screen.json`: Claude Sonnet, 7 agents, 21 batches.
    - 166 §§ and 216 pairs (`python3 tools/transcription/cum_div.py screen work/cum_div/screen2 8 --all --skip work/cum_div/screen --min 0.14`).
    - Every § with English gets its closest Grotius section (cosine 0.14 or more; 0.10-0.17 occur, the first screen took 0.17 and up). The Prolegomena and Chapters I and V also get the closest of Grotius's sections on the ground of natural law (Prol. 6-16, I.1.9-17).
    - Then `cum_div.py verify` must read both screen dirs (to add), Claude Opus verifies, then `cum_div.py write` with both verify dirs.

## Update 2026-12-28 (second): readers in, applied

All 12 readers of the jobs above are in. Applied in the working tree, with no version step (1.4 comes after the verify round):

- Flags second reading (Claude Opus, 11 flags): 3 kept, 8 revised, 0 dropped. Applied by a driver around `flags_second.merge_edition` (scratch `j17/drv/fs2_apply.py`), flags only; `work/flags2_j17/cumberland-de-legibus-1672/summary.json`. The reader doubted its own verdicts on V.56|5 and V.51|12; applied as given. The description sentence is in `en_align_cum.py`.
- Crops: Latin by `fix_cum72.py` (CUM72 200, 322, 428; CUM72M 52). Errata 458 "a[?]." stays. Maxwell by `fix_max27.py` (20 pages, 29 marks; the neighbouring misreadings the reader named were each checked on the crop first; scan 331 two corrections). Marks left: 6 on scans 363-364 (tear). Recorded in `texts/cumberland-de-legibus-1672/README.md`.
- Rebuilt: export_tr, cum72_data, converter, en_align_cum. Latin units changed: Prol.18, III.2, V.44, IX.10. Three flags (V.41, VII.6, IX.18) dropped by en_align_cum because their English was a misreading; the description says so. 73 flags.
- `jbp_open.py`: Cumberland at 1.4, 2026-12-28; g30, g48, g67 marked checked. open.json: greek 0, doubt 7.
- Citations: `cum_cite.py merge` with the three memory loci (c06 Tusc. 5.29, c08 Off. 3.23, c10 ND 1.51) found word for word in work/latlib/segments.json (CHECKED in the script; no reader needed). 11 rows. `cum_merge.py` takes step C (date 2026-12-28 for the passes that have C rows). Cicero 3 -> 10 rows, Grotius 2 -> 6, Seneca unchanged. Then the converter and `link_editions.py --to grotius-de-jure-belli-1646` (it also rewrote other editions' Grotius tables, adding toScore and moving 4 toUnits in Pufendorf's: those were restored to HEAD).
- Divergences: `cum_div.py verify work/cum_div/screen2 work/cum_div/verify2 0.4 --skip work/cum_div/verify`: 29 pairs, 4 batches. Jobs file `work/open_problems/j17/jobs_div_verify.json` (Claude Opus, 4 agents).

Next (1.4): `python3 tools/transcription/cum_div.py write work/cum_div/verify,work/cum_div/verify2 2026-12-28 --write`; then the converter and link_editions for the Grotius table if needed; edition.json 1.4, CHANGELOG, PLAN (line 84 "Not done yet" to rewrite), OPEN_PROBLEMS lines; checks.

## Update 2026-12-28 (third): Cumberland 1.4

- Divergence verify (Claude Opus, 4 agents, 29 pairs): 26 kept, 3 rejected. `cum_div.py write work/cum_div/verify,work/cum_div/verify2 2026-12-28 --write`: 26 items in the layer (2 old, 24 new); V.22 and V.37, kept at 0.45, fall below 0.5. The pass `source` names the 14 items on Grotius I.1.10 (list `ONE` in cum_div.py).
- Converter rerun for `layers/divergences.json`. It drops toScore from the Cumberland Grotius reuse table; the linked copy was put back (rows and passes unchanged), so link_editions did not need to run again.
- edition.json 1.4 (2026-12-28), CHANGELOG 1.4, PLAN line on what was not done rewritten. Checks on a server on 8017: check_edition OK (26 divergence items), check_links OK.
- Still open: 7 marks of doubt (errata scan 458; Maxwell pp. 155-156, a tear); 4 mentions without a citation row (VII.9 Thucydides through Grotius not found); scope questions 32.1 and 32.2.

## State on 2026-12-28

J17 finished in Cumberland 1.4 (2026-12-28). Still open: 7 marks of doubt (errata scan 458; Maxwell pp. 155–156, a tear, one open copy), the Thucydides quotation in VII.9 not found in Grotius, and the scope questions 32.1 (Hobbes) and 32.2 (collating other copies).
