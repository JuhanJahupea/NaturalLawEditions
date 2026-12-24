# Plan: Grotius, *Mare liberum* (Leiden 1609)

Rank 13 of `docs/NLEC_PLAN.md`, series no. 10. Edition id `grotius-mare-liberum-1609`. With `grotius-de-jure-praedae-1605`, whose chapter XII it revises.

## Step 0: the base (2026-12-16)

Choice: the first edition, Leiden: Louis Elzevir, 1609, anonymous.

Editions: Leiden 1609; Leiden 1618, with Grotius's name (archive.org [bub_gb_9AutU4aFPyAC](https://archive.org/details/bub_gb_9AutU4aFPyAC), 123 leaves); later reprints. The 1609 text is the one Grotius issued from chapter XII of *De iure praedae*. The 1618 copy is the check copy for doubtful readings only.

## Witnesses

- Base: Koninklijke Bibliotheek, The Hague, 893 G 6, archive.org [ned-kbn-all-00009105-001](https://archive.org/details/ned-kbn-all-00009105-001): 96 images at 600 ppi (ProQuest Early European Books), djvu OCR. Collation [XII], 42 [=66], [II] p.
- Leaves: title (8), "Capita dissertationis" (9), dedication "Ad principes populosque liberos orbis Christiani" (10–14), the text from leaf 15, chapters I–XIII. To be mapped at step 1.
- English: *The Free Sea*, trans. Richard Hakluyt, ed. David Armitage (Liberty Fund, 2004). OLL [titles/859](https://oll.libertyfund.org/titles/859). OLL answers 403 to this session; the user supplies the PDF text. The volume also prints Welwod's critique and Grotius's reply; they stay out.

## Step 1: transcription (2026-12-16)

`texts/grotius-mare-liberum-1609/MLB09.json`, 80 scans; method and checks in its README. First reading by Claude Sonnet (4 batches), second reading of every page by Claude Opus (8 batches): 262 corrections, then 244 spaces before commas taken out.

## Step 2: units and English (2026-12-16)

- The print has no paragraph breaks inside the dedication or a chapter. `tools/transcription/mlb09_data.py` cuts them where Hakluyt's English begins a paragraph (alignment by sentence length, parts of 300 characters or more): 96 cuts. Units: Tit, Cap, Ded.1–12, I.1–XIII.5, App.1–3; 115 units, median 699 characters. The sixteen errata of the print applied; nine run-together words spaced. `tools/convert_grotius_mare_liberum_1609.py` writes `text.json`.
- English: `tools/transcription/en_extract_freesea.py` reads the OLL PDF of *The Free Sea* (note calls and Armitage's notes dropped); `en_align_mare.py` aligns each section, divides the English among the units, aligns each unit again, and takes the Greek passages from the Latin (the PDF lacks many Greek letters). 113 units, 435 groups, 341 one to one. Tit and Cap have no English.
- Checks: `check_edition.js` OK, `check_links.js` OK.

## Steps 3–7 (2026-12-16)

- Sources: *De jure praedae* (the collection's edition), Cicero, Seneca, Justinian (see `editions/grotius-de-jure-praedae-1605/provenance/PLAN.md`).
- Reuse: *De jure praedae* 136 rows, Cicero 8, Seneca 7, Digest 14; every row read by Claude Sonnet.
- Divergences: 112 sections against the *De jure praedae* sections they reuse or most resemble; 119 pairs give the same answer, none a different one.
- Incoming: *De iure belli ac pacis* 13 rows. Translation flags 45; glosses 31.

## Checklist

- [x] 0. Witness: base print, scan, check copy, Liberty Fund's text
- [x] 1. Transcription and QC against the OCR
- [x] 2. Units (dedication, chapters I–XIII, cut at Hakluyt's paragraphs); English layer from Hakluyt
- [x] 3. Sources
- [x] 4. Reuse: chapter XII of *De iure praedae*; Cicero, Seneca, the Digest
- [x] 5. Divergences (none from *De jure praedae*)
- [x] 6. Incoming links (Grotius 1646)
- [x] 7. Build; glosses; translation flags; catalogue; checks; changelog

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 45 flags read, 26 kept, 11 revised, 8 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/grotius-mare-liberum-1609/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_mare.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
