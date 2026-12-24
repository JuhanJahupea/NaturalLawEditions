# J05 resume note (2026-12-24)

J05: DJNG (pufendorf-de-jure-naturae-1688). Items 1.1, 1.3, 1.4, 1.5, 1.6, 1.10, 35.2, and the two English-layer items (VI.2 order; Barbeyrac's other reorderings). Brief: /tmp/claude-0/s/998259627692/scratchpad/brief_j05.md (may be gone; TRIAGE.md lines 388-398 hold the steps).

J05 stopped at a reader stop. No edition data changed. The edition files are as committed (DJNG 1.2, De officio 1.4). Only scripts and prompts changed. They can be committed as tools or left for the end of J05. They change no data until they are rerun.

## Files changed or added (repository paths)

- tools/transcription/ken_data.py (modified): ORDER table. Kennett's VI.2 §§ X, XI, XII go with Latin §§ 11, 12, 10. The numerals stay as printed. A comment records that Kennett follows the Latin in III.6, VIII.6 and VIII.7.
- tools/transcription/ken_align.py (modified): `carry()`. A unit whose English is unchanged but whose Latin spans or groups changed keeps each flag whose Latin phrase stands in one group and whose English phrase stands in that group or the group next to it. A unit whose English changed loses its flags, which are then read again. The description keeps the old text after "flags: translation problems." (the second-reading sentence) and gains a sentence on VI.2.
- tools/transcription/ken_flags.py (modified): `--units A,B --dir DIR` for `batches` and `merge`. New modes `second` (Claude Opus second reading of those units' flags, FLAGS_SECOND_PROMPT.md) and `second-merge` (applies the verdicts with flags_second.merge_edition, writes the layer, adds a sentence to the description; no version step, no CHANGELOG).
- tools/transcription/djn_1672.py (new): modes `lines`, `collate`, `checks` done. `layer` not written yet. Helpers `fetch`, `crop_lines`, `stack` and `place_lines` (archive.org page images of 1672 and 1706, line crops) are ready for the doubts batch.
- tools/transcription/ken_notecheck.py (new): builds the Kennett note-call batch.
- tools/transcription/KEN_NOTES_PROMPT.md (new), tools/transcription/ADDITIONS_CHECK_PROMPT_DJN.md (new).

## Done

1. Barbeyrac's other reorderings (djn_map.py: III.6, VIII.6, VIII.7). Checked by content. Kennett follows the Latin there. English § IV of III.6 is drunkenness (Latin § 4). § V is minors (Latin § 5). The English has VIII.6 §§ XV, XVII, XIX and VIII.7 §§ IX, XIII, which Barbeyrac leaves out. A length-ratio scan of all §§ found no other misplaced pair. Only VI.2 is reordered.
2. VI.2 re-pair. A rebuild (ken_data.py, then ken_align.py) changes only VI.2.10, VI.2.11 and VI.2.12 in english_kennett.json. In english.json it changes those three and the four realigned units. Flags: 1,721 kept, 13 carried to new groups (I.3.11 1, V.4.7 6, VIII.3.16 6), 0 lost in carrying, 4 dropped with the old VI.2.11 and VI.2.12 pairs (all four had en ""). The rebuilt files are kept in work/djng_en/vi2_build/. The committed files were put back.
3. Remap (item 1.1, step 4). All flags of the layer quote Latin that stands in their current pair (0 failures, of which 286 flags in the 94 units the slips changed). ken_align.py's fresh split differs in I.3.11, IV.8.11 and V.4.7 (and the grouping of VIII.3.16). On rerun their flags are carried by quote. The requote is therefore done in effect. The fresh split is applied on the next rerun.
4. Collation (item 1.3, step 1). `python3 -I tools/transcription/djn_1672.py lines` and `collate`. Letters: 1688 2,558,995, 1672 OCR 2,234,133; 73.3% of 1688 covered by anchors. 1,523 candidate additions (1,515 in §§, 7 in the preface, 1 heading), 358,549 letters of the 2,544,400 in §§. 19 whole §§: II.3.21, II.4.2, II.4.5-15, IV.9.4, VII.2.21-24, VII.3.9. II.4.1, 3, 4 are 94-99.7% added, so II.4 is in effect a chapter new in 1684. Output: work/djng/collate/collation.json.
5. Boundary check batch built (40 items, stratified, seed 1672). Item A03 (IV.1.4) already shows one boundary error: 1672 has "significandi vocabulis", 1688 "significandi, id est, certam in animo ideam excitandi, vocabulis". The letters "andi" shared by significandi and excitandi moved the cut. The `layer` mode should snap edges to whole words that differ (a word-level diff of the edges), not only to word ends.

## Reader jobs ready (none run)

| jobs file | model | agents | content |
|---|---|---|---|
| work/djng/collate/check/jobs.json | Claude Opus | 2 (AC01, AC02) | 40 addition boundaries, 20 each, with 1672 page crops (work/djng/collate/check/img/) |
| work/djng_en/notecheck/jobs.json | Claude Opus | 1 (KN01) | Kennett: 11 pages, 11 questions (5 unplaced notes, 12 calls in 6 questions), 22 crops |
| work/djng_en/flags_vi2/jobs.json | Claude Sonnet | 1 (KF01) | first translation-flag reading of VI.2.10-12 on the new pairing (3 units, 75 pairs, 47 KB) |

The KF01 batch was made from the re-paired layer. Before its merge, rerun ken_data.py and ken_align.py (below), so that the layer has the same pairs.

## Not done (in order)

1. Doubts and ligatures batch (items 1.4, 1.5, 1.6; step 2). Not built. 42 places:
   - 17 marks of doubt ("[?]" in text.json): I.4.2, II.3.3 (two), II.3.7, II.5.17, II.5.18, III.1.7, III.5.8, III.6.11, III.7.3, IV.2.5 (two), IV.8.11, IV.9.7, V.7.9, VI.1.30, VIII.10.8. Find them in work/djng/tr/DJN88/s*.json.
   - 11 doubtful readings (SETTLE in djn_data.py): scan 98 I.2.4 "ταῖς"; 148 I.6.10 "extrinſecæ"; 259 II.4.18 "28"; 261 II.4.19 "15"; 405 IV.1.13 "πλεονεξίας"; 479 IV.6.13 "l. 2."; 648 V.13.9 "1585"; 650 V.13.9 "fidæ"; 892 VIII.3.16 "l."; 950 VIII.5.1 "tranſmittere"; 1004 VIII.11.7 "subterfugerè" (djn_data.py line 267).
   - 14 στ ligatures (SLIPS entries with reason "the στ ligature, transcribed as ς"): scans 128, 131, 133, 415 (προσάπτετε, given σ), 698, 699, 702 (two), 703, 790 (four entries, five words), 986 (προσάγματα, given σ; the Greek word is probably προστάγματα).
   - Plan: a script tools/transcription/djn_doubts.py that imports djn_1672 (fold, stream, units88, align, crop_lines, stack). 1688 crop: the PDF work/djng/ia/in.ernet.dli.2015.88506/dli88506.pdf at 600 ppi, line bands as in djn_slipcheck.py (`lines_of`, `band`). 1672: map the folded 1688 position through `align(units88, stream('1672'))`. 1706: the same with `stream('1706')`. Crop 5 lines in each print and stack the three with labels. Two Claude Opus agents: D1 the 17 doubts, D2 the 11 readings and 14 ligatures. The verdicts become SETTLE or SLIPS entries in djn_data.py. Misprints stay as printed.
2. Apply the readers' outputs:
   - AC01/AC02: write `layer` mode of djn_1672.py. It writes editions/pufendorf-de-jure-naturae-1688/layers/additions-1684.json (kind variants; type "added in 1684"; otherLink the 1672 page, https://archive.org/details/samuelispufendor1672pufe/page/n<leaf>/mode/1up) and work/djng/collate/units.json. It also adds the layer entry to djn_edition.py (id additions-1684, default false, tag "1684", otherTag "1672"). Apply the verdicts of the 40, and report the error rate.
   - KN01: a NOTEFIX table in ken_data.py; rerun ken_data.py, ken_align.py.
   - KF01: `python3 -I tools/transcription/ken_flags.py merge --units VI.2.10,VI.2.11,VI.2.12 --dir work/djng_en/flags_vi2`, then `... second --units VI.2.10,VI.2.11,VI.2.12 --dir work/djng_en/flags_vi2` (makes work/djng_en/flags_vi2/second/jobs.json, Claude Opus, 1 agent), then after that reading `... second-merge --units VI.2.10,VI.2.11,VI.2.12 --dir work/djng_en/flags_vi2`.
3. 35.2 (De officio). Put `earliest` on the rows of editions/pufendorf-de-officio-1673/passes/pufendorf-barbeyrac-1734.json. Rows whose Latin § passage is in 1672 get "Pufendorf 1672". Rows on a 1684 addition get "not found", with reuse.earliest.witnessLabels in its edition.json (for example "not in Lund 1672: added in 1684, later than De officio") and showReason. Rerun `python3 tools/convert_pufendorf_de_officio_1673.py work/off73_data.json`, then `python3 tools/link_editions.py --to pufendorf-barbeyrac-1734`. Check that no other reuse table changes. The dating note comes from tools/source_dating.py (shared tool): report it if it needs a pair-specific text. De officio 1.4 to 1.5.
4. DJNG rebuild: `python3 -I tools/transcription/djn_data.py`, `python3 tools/convert_pufendorf_de_jure_naturae_1688.py work/djng/data.json`, `python3 -I tools/transcription/djn_edition.py` (its version is hardcoded '1.1': set '1.3', and keep the edition.json fields the flags job added by hand), the converter again, then djn_shared, djn_merge, djn_div and djn_gloss if the text changed. Version 1.2 to 1.3, CHANGELOG entry, provenance/PLAN.md section, texts/pufendorf-de-jure-naturae-1688/README.md ("17 marks of doubt remain").
5. Checks: `node tools/check_links.js http://localhost:8000/`; `node tools/check_edition.js pufendorf-de-jure-naturae-1688 work/djng/data.json http://localhost:8000/`; `node tools/check_edition.js pufendorf-de-officio-1673 work/off73_data.json http://localhost:8000/`.
6. OPEN_PROBLEMS replacement lines for 1.1, 1.3, 1.4, 1.5, 1.6, 1.10, the VI.2 line and 35.2 (none is closed yet).

## Commands to resume

```
cd /home/user/NaturalLawEditions
python3 -I tools/transcription/ken_data.py        # VI.2 re-pair (english_kennett.json)
python3 -I tools/transcription/ken_align.py       # realign; 13 flags carried, 4 dropped
# then the merges above, as the outputs come back
```

The downloads are in work/djng/collate/img1672/ (44 leaves) and work/djng/collate/img1706/ (1 leaf). The page images come from archive.org only.
