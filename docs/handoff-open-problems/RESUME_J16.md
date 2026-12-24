# Resume note: J16 (Heineccius: doubts, Greek, numerals, Pufendorf in Latin)

Written 2026-12-24, at the stop the user asked for. Items 33.1, 33.2, 33.3, 33.5, 33.6 of `docs/OPEN_PROBLEMS.md`. Brief: `/tmp/claude-0/s/998259627692/scratchpad/brief_j16.md` (the scratchpad may be cleared; its rules are in TRIAGE.md J16 and in the job brief of the coordinator).

## Done

- 33.3, closed: the concordance of the printed § numerals and the cross-references, by script (`tools/transcription/hei38_data.py`). 1,031 references, 1,030 linked (`xr` in `text.json`), "cited at" lists in the data. `provenance/numerals.json` (written by `tools/convert_heineccius_elementa_1738.py`). Version 1.3 of the edition, CHANGELOG and PLAN written. Checks OK (below). Ready to commit.
- Prepared for the reader round (none started):
  - Reuse against Pufendorf, *De iure naturae et gentium* 1688 (DJN): `python3 tools/transcription/hei_shared.py --src DJN` wrote `work/j16/reuse_djn/` (196 S rows; 16 legal citations dropped by script); check batches `work/j16/reuse_djn/check/k000-k004.txt` (180 rows), by `hei_merge.py work/j16/reuse_djn check work/j16/reuse_djn/check --src DJN`.
  - Citation rows (step C) for Grotius, *De officio* and DJN citations to the § that no row covers: `python3 tools/transcription/hei_cite.py batches work/j16/cite` wrote `work/j16/cite/in/c000-c004.txt` (87 citations: JBP 47, DJN 39, OFF 1). `hei_cite.py list` gives every mention and why it is skipped.
  - Divergences against the Latin of 1688: `python3 tools/transcription/hei_div.py screen work/j16/div_djn 8 --djn` wrote `work/j16/div_djn/in/d000-d012.txt` (103 §§, 110 pairs; 53 cited, 57 reuse). All 13 pairs of the old PUF34 layer are among them.
  - Doubts and Greek on the page images: `python3 tools/transcription/hei_crops.py work/j16/crops` wrote 43 crops (Getty and Naples copies of each place) and `work/j16/crops/in/o00.txt`, `o01.txt` (22 items: 6 doubts, 16 Greek).
  - Prompts: `tools/transcription/GREEK_DOUBT_PROMPT_HEI.md`, `LEAN_CHECK_PROMPT_HEI_DJN.md`, `LEAN_CITE_PROMPT_HEI.md`, `LEAN_DIV_SCREEN_PROMPT_HEI_DJN.md`, `LEAN_DIV_VERIFY_PROMPT_HEI_DJN.md`.
- Seen on the crops already: g160 (I.238, "τὰς σφόδρα, δρα, εὐσεβεστάτους"). "δρα," at the foot of Getty p. 189 (scan 225) is the catchword, set right under the last line; the transcription took it into the body. The Naples p. 190 begins "δρα, εὐσεβεστάτους". A transcription error, not a misprint. The Opus round confirms it.

## Next

1. Round 1 (14 agents, all independent): `work/j16/jobs_round1.json`.
   - Agents 1-2, Claude Opus: doubts and Greek on the crops (`GREEK_DOUBT_PROMPT_HEI.md`), 22 and 23 images. Out: `work/j16/crops/out/o00.json`, `o01.json`.
   - Agents 3-7, Claude Sonnet: DJN reuse rows, 36 each. Out: `work/j16/reuse_djn/check/out/k00N.json`.
   - Agents 8-10, Claude Sonnet: citations, 36, 36, 15. Out: `work/j16/cite/out/c00N.json`.
   - Agents 11-14, Claude Sonnet: divergence screen, 32, 24, 24, 23 §§. Out: `work/j16/div_djn/out/d0NN.json`.
2. Round 2 (Claude Opus), after agents 11-14: `python3 tools/transcription/hei_div.py verify work/j16/div_djn work/j16/div_djn_v --djn` writes `work/j16/div_djn_v/in/v*.txt` (8 pairs a batch); a jobs file like round 1 with `LEAN_DIV_VERIFY_PROMPT_HEI_DJN.md`, 2-3 batches an agent; out `work/j16/div_djn_v/out/v*.json`.
3. Apply (no readers). Date 2026-12-24 or the day of the work. Version 1.4.
   1. DJN reuse pass: `python3 tools/transcription/hei_merge.py work/j16/reuse_djn write work/j16/reuse_djn/check <date> --src DJN`, then with `--write`: `editions/heineccius-elementa-1738/passes/pufendorf-de-jure-naturae-1688.json` (ids 9000+).
   2. Citation rows: `python3 tools/transcription/hei_cite.py write work/j16/cite <date>`, then with `--write` (step C rows, ids 1500+, 3500+, 9500+, into the three passes). The batches counted as covered the DJN S rows of 8 words or more (11 citations: C024 C041 C049 C058 C059 C063 C073 C091 C094 C112 C157); if the check drops such a row, that citation has no row: read it by hand or note it.
   3. Divergences: `python3 tools/transcription/hei_div.py write work/j16/div_djn_v <date> --djn`, then `--write`: `passes/divergences-pufendorf-de-jure-naturae-1688.json`. Delete `passes/divergences-pufendorf-barbeyrac-1734.json` (13 items on the French).
   4. Converter `tools/convert_heineccius_elementa_1738.py`: in TEXTS replace the PUF34 entry by `('DJN88', 'pufendorf-de-jure-naturae-1688', 'Samuel Pufendorf', 'De jure naturae et gentium libri octo', 'Amstelodami: apud Andream ab Hoogenhuysen, 1688', '1688', 'la', 'The pufendorf-de-jure-naturae-1688 edition of this collection.')`; add the text id to EXTRA. `edition.json`: the divergences tooltip (now "De jure naturae et gentium in Barbeyrac's French").
   5. Text corrections from agents 1-2: each a FIXES entry in `tools/transcription/fix_hei38.py` (scan, field, old, new, why); g160: move "δρα," from the body of HEI38 scan 225 to its `catch`. Misprints of the print stay as printed (record them in the gloss note). Then `python3 tools/transcription/fix_hei38.py --write`, `python3 tools/transcription/export_tr.py heineccius-elementa-1738 HEI38 HEI38N`, `python3 tools/transcription/hei38_data.py work/j16/data3.json`.
   6. Text changes move offsets. Before converting, keep a copy of `text.json`; after converting, move the `at` spans of every pass, of `layers/glosses.json` and the `fr` spans of `layers/english.json` (keep every flag's verdict) from the old text to the new (a small script with difflib, e.g. `tools/transcription/hei_migrate.py`), then convert again so the tables carry the moved spans. If no text changes, skip.
   7. Gloss notes of the 16 Greek items: say what the images show (transcription error corrected, or misprint of 1738 with the correct form). `layers/glosses.json` is built by the shared `jbp_gloss.py` from `work/hei_gloss`; change the notes by a Heineccius script, not by hand. `tools/transcription/jbp_open.py` (shared, J15 and J17 use it) lists a gloss whose note says "misprint", "error" or "transcri": the misprints will stay listed; say so in 33.2.
   8. `(cd tools && python3 convert_heineccius_elementa_1738.py ../work/j16/data3.json)`, then `python3 tools/link_editions.py --to grotius-de-jure-belli-1646 --to pufendorf-de-officio-1673 --to pufendorf-de-jure-naturae-1688`. link_editions also rewrites the other tables on those texts (it adds `toScore`): restore those from HEAD (`git show HEAD:reuse/<file> > reuse/<file>`) unless the coordinator wants them.
   9. `python3 tools/transcription/jbp_open.py heineccius-elementa-1738` (or tell the coordinator), version 1.4, CHANGELOG, PLAN ("Sources the collection holds": DJN in Latin now), checks: `node tools/check_edition.js heineccius-elementa-1738 work/j16/data3.json http://localhost:8000/`, `node tools/check_links.js http://localhost:8000/`.

## Checks at the stop (version 1.3)

- `node tools/check_edition.js heineccius-elementa-1738 work/j16/data2.json http://localhost:8000/`: OK (650 units; 132 rows, 47 divergence items of 7 pass files). The first run failed on `citedBy`: `hei38_data.py` now writes the "cited at" lists.
- `node tools/check_links.js http://localhost:8000/`: stops on `reuse/mackintosh-vindiciae-1791__price-love-of-country-1790.json`, missing while another job renames it. Run with that file read as empty (a preload in the scratchpad): 220 tables, 20,095 rows, 8,608 link targets; the one problem is that missing table. Nothing on Heineccius.

## Files

- Backups: `work/j16/edition.before/` (the edition before J16), `work/j16/reuse.before/`, `work/j16/catalogue.before.json`, `work/j16/data0.json` (the data of 1.2; its hash matches the old provenance README).
- Data: `work/j16/data2.json` (1.3).
