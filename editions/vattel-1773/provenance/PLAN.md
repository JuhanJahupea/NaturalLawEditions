# Plan: vattel-1773

The edition was converted from the Vattel 1773 working edition, which is outside this repository (`README.md`). This file starts with version 1.27 (2026-12-30). It gives the sources and the build order of the layer "1773 changes". The method log of the working edition gives the rest.

## The layer "1773 changes" (`layers/changes-1773.json`)

- Base: Neuchâtel 1773. Other print: the first edition, Londres [Neuchâtel] 1758, 2 vols 4°.
- The first 67 items (ids `<unit>~<n>`) come from the working edition: a collation of OCR of 1758 against the 1773 transcription, changes of 8 tokens or more (method log, step 7).
- The small changes (ids `<unit>~s<n>`, 321 items) come from `tools/transcription/vat_1758.py` (job 21 of `docs/handoff-open-problems/CHANGES_LAYERS.md`). Their record is `provenance/changes-1758.json`: the new items, the 1758 pages of the first items, the first items whose notes are now marked whole, and the 119 slips of the press in 1773 that are not items (`misprints1773`).
- Witness of 1758: the facsimile in the Classics of International Law (Washington: Carnegie Institution, 1916). Three scans of each volume on archive.org, each with a djvu OCR. Vol. 1 (Préface, Préliminaires, Livres I–II): `ledroitdesgensou01vattuoft`, `ledroitdesgensou0001parm`, `ledroitdesgenso00laprgoog`. Vol. 2 (Livres III–IV): `ledroitdesgensou02vattuoft`, `ledroitdesgensou0002parm`, `ledroitdesgenso00fenwgoog`. Vol. 1 opens with Lapradelle's introduction; the collation starts at the title page of 1758. The links go to the `parm` scans, whose page numbers run without gaps.
- Not used: `bub_gb_92U8AAAAcAAJ` (t. I of the 12° edition of 1758) and `ledroitdesgensou00vatt` (the Leide edition of 1758). Both are other settings. Leide is an open problem: the editor of 1775 says the 1773 text follows it.
- Readers: Claude Sonnet read the places in doubt on crops of the page images (`tools/transcription/READ_PROMPT_V58.md`), and looked for the notes no OCR found (`NOTES_PROMPT_V58.md`). Claude Opus checked a third of the readings and every doubtful one (`CHECK_PROMPT_V58.md`), read the places a stricter vote sent, and read two samples of the changes the script confirmed. The decisions on the readings the rules leave doubtful are the table `DECIDE` in `vat_1758.py`.
- Rule for 1773 misprints: a clear slip of the press where 1758 has the right word (a non-word, a slip of agreement, a doubled word, a one-letter or like-sounding slip) is not an item. A reading that could be a change of wording is an item; where in doubt, the item says so.

## Build order

Downloads and working files are in `work/vattel1758/`, which git does not track. Run from the repository root.

1. `python3 -I tools/transcription/vat_1758.py streams`: parse the six OCRs (downloads in `work/vattel1758/dl_<archive.org id>/`).
2. `python3 -I tools/transcription/vat_1758.py collate`, then `judge`: places where an OCR differs from 1773, and the vote at each.
3. `python3 -I tools/transcription/vat_1758.py batches`: round 1 of the readers (a jobs file). `round2`: round 2. The readers' outputs go to `work/vattel1758/read/out/`.
4. `python3 -I tools/transcription/vat_1758.py relink`: the 1758 pages of the first 67 items.
5. `python3 -I tools/transcription/vat_1758.py apply`, then `record`: the readings applied and classed, and `provenance/changes-1758.json` written.
6. `python3 -I tools/transcription/vat_1758.py layer`: the layer, the first items with the record merged in.
7. With the working edition: `python3 -I tools/transcription/vat_1758.py mark <edition_data>/data.json` writes the record into data.json (the marks, through `mil_collate.mark_data`, in data.json's numbering of the notes). Then `python3 tools/convert_vattel_1773.py <edition_data>` checks that the items it reads back match the record. It writes the same layer as step 6.
8. Checks: `node tools/check_edition.js vattel-1773 <data.json> <viewer base URL>` and `node tools/check_links.js <viewer base URL>`.
