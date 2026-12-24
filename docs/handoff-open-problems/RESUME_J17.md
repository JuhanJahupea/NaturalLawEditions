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
