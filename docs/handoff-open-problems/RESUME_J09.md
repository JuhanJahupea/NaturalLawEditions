# J09 resume note (Mackintosh), 2026-12-24

State: the apply step is done and the four editions are consistent. vg, lp and ds are at 1.1 (2026-12-24) with CHANGELOG entries and PLAN step 7; sf has no data change (1.0) and a PLAN step 7. All four pass check_edition; check_links passes. Nothing is committed.

## Rebuild (the scripts are the source of truth)

For vg, lp, sf:

    python3 tools/transcription/mvg_data.py <key> work/mackintosh/<key>
    python3 tools/transcription/mvg_qc.py <key>
    python3 tools/transcription/mvg_edition.py <key> work/mackintosh/<key>/data.json
    (cd tools && python3 convert_mackintosh.py <key> ../work/mackintosh/<key>/data.json)
    python3 tools/transcription/mvg_reuse.py <key> --write
    (cd tools && python3 convert_mackintosh.py <key> ../work/mackintosh/<key>/data.json)
    python3 tools/transcription/mvg_gloss_check.py <key>

For ds, first `python3 tools/transcription/mvg_1800.py make` (it reads work/mackintosh/ds1800/round1.json, check_items.json, out2_*.json and work/mackintosh/ds/data.json, and writes work/mackintosh/ds/changes1800.json). Then the chain above, with `../work/mackintosh/ds/changes1800.json` as the third argument of convert_mackintosh.py. mvg_reuse.py sf --write makes an empty editions/mackintosh-state-of-france-1815/passes/ folder: remove it.

If catalogue.json conflicts with main after the merge of PR #110, take main's file and rerun convert_mackintosh.py for vg (Price is now price-love-of-country-1789) and ds.

## Done

- Vindiciae: 41 French places read on both copies (Claude Sonnet, then Claude Opus on 11). 6 corrections in FIX_VG. Price rows set on London 1789, p. 34.
- Letter: 75 places where neither OCR reads the text, read on the images (Claude Sonnet, then Claude Opus on 9). 4 corrections in FIX_LP. Page breaks of the second column of No. IX (COLUMN_LP).
- Discourse: the layer "1800 edition" rebuilt from the page reading of the 1800 film: 191 changes in 175 items and 17 additions, 192 items (mvg_ds1800.py, mvg_1800.py). FIX_DS "mangent leur prisonniers". Montesquieu rows with the 1749 page.
- State of France: the restored passage read again on both copies (no difference); the notes collated after the LINE fix in mvg_collate.py (no place).

## What remains

- Discourse, Winch's note 13: the punctuation of its two notes (foot of p. 37, leaf 40) was not checked on the image; the words agree with Winch and Tesseract. One Claude Opus check on a crop of the foot of leaf 40 would close it.
- Discourse, note 19: semicolon or comma after "Shipley's Works" (leaf 57 or 58). Note 23: the comma after "ουν", the grave of "τὼν", the breathing of "ετι" (leaf 62).
- Letter: words read by one OCR only (593) were not read on the images.
- The `<LINE>` pattern that skips caption lines (notes) is still in mvg_reuse.py montesquieu() (left as the coordinator asked) and, outside J09, in kames_collate.py, mhv_slipcheck.py, mil_collate.py and tob_data.py.
- docs/OPEN_PROBLEMS.md lines for 5.2, 5.4 to 5.7: in the J09 report to the coordinator.
