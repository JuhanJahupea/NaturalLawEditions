# Plan: Grotius, *De iure praedae commentarius* (written 1604–1605)

Rank 13 of `docs/NLEC_PLAN.md`, series no. 18. Edition id `grotius-de-jure-praedae-1605`. *Mare liberum* (no. 10) is a separate edition, `grotius-mare-liberum-1609`.

## Step 0: the base (2026-12-16)

Choice: the text of Grotius's manuscript as H. G. Hamaker printed it (The Hague: Nijhoff, 1868), transcribed from the scan. The manuscript is the check witness.

The work stayed in manuscript until 1868. Chapter XII was revised and printed as *Mare liberum* (Leiden 1609). The manuscript, Leiden University Library BPL 917, was found among Grotius papers sold in 1864.

Options:

1. The manuscript, BPL 917. Not chosen. It is the autograph and the authority. It is a working draft: struck passages, interlinear additions, marginal citations, Greek, notes keyed by signs (seen on fol. 27r). A text from it would be a new critical edition. A transcript by Blom and Waszink (2004, TEI) is at DANS (doi 10.17026/DANS-X4T-X8ME) with restricted access.
2. Hamaker 1868. Chosen. Hamaker printed the text "ex auctoris codice". The print is complete: chapters I–XV, Grotius's citations as footnotes, his list of documents at the end.
3. The Carnegie edition (Oxford 1950): vol. I Williams's translation, vol. II a collotype of the manuscript. No Latin text. Liberty Fund reprints vol. I.

The edition is dated 1605 by the manuscript (Leiden: 1604–1605). The print is 1868.

## Witnesses

- Base: Hamaker 1868, archive.org [HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker](https://archive.org/details/HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker): a Google scan uploaded at 600 ppi, 392 leaves, hOCR (`work/praedae/ham.*`).
  - Leaves 12–19: Hamaker's Praefatio (pp. V–XII). Its last page lists corrections ("CAPUT XII ... vs. 26 INPERUNTUR: INSERUNTUR"). They are applied in the transcription.
  - Leaves 20–23: Conspectus operis (pp. XIII–XVI), Hamaker's table of contents.
  - Leaves 24–364: the text, pp. 1–341. Chapter starts: I p. 1, II (Prolegomena) 7, III 31, IV 43, V 57, VI about 60, VII 66, VIII 84, IX 122, X 127, XI 163, XII 204, XIII 267, XIV 300, XV 316.
  - Leaves 366–382: Documenta, pp. 343–359. Grotius's list of the documents he meant to add, then the documents Hamaker printed.
- Check copies of Hamaker: Google scans [ledroitdeprised02hamagoog](https://archive.org/details/ledroitdeprised02hamagoog) (Harvard) and [ledroitdeprised01hamagoog](https://archive.org/details/ledroitdeprised01hamagoog) (Oxford).
- Manuscript: Leiden University Libraries, BPL 917, 164 fols., [362 scans](https://digitalcollections.universiteitleiden.nl/view/item/274332), IIIF, public domain. Read where Hamaker's text is in doubt.
- English: *Commentary on the Law of Prize and Booty*, ed. Martine Julia van Ittersum (Liberty Fund, 2006), the translation of Gwladys L. Williams (1950). OLL [titles/1718](https://oll.libertyfund.org/titles/1718). OLL answers 403 to this session; the user supplies the PDF text.

## Left out

- Hamaker's Praefatio, Conspectus operis and his bracketed additions in the notes (exact loci such as "[p. 324. 1. vs. 5]", "[D. 47. 10.]").
- The documents Hamaker printed after Grotius's list. They are not Grotius's text. The list itself is in.
- The Liberty Fund editor's introduction, notes and appendices.

## Units (settled at step 2)

- Chapters I–XV, numbered units: `II.10` = Caput II, ¶ 10. Ids like `II.reg3` were dropped: Grotius's divisions nest unevenly (Pars, Articulus, Problema, Conclusio, Corollarium) and many are side notes only.
- A unit is a paragraph of Hamaker, split again where a divisional side note of Grotius stands beside a new sentence (if the note stands beside a sentence that began above, the unit starts with that sentence), and cut at a paragraph start of the English of 2006 where a paragraph runs past 6,000 characters (77 cuts). 322 units, median 1,766 characters, longest 5,885.

## Sources (step 3, 2026-12-16)

- Cicero and Seneca (`cicero-latin`, `seneca-latin`, as for Thomasius and Grotius 1646).
- Justinian: the whole Digest, the Institutes and the Codex from The Latin Library (`tools/transcription/justinian_sources.py`: 13,278 segments, by lex or paragraph; text ids `digest-latin`, `institutes-latin`, `codex-latin`). Grotius cites the Corpus iuris on almost every page.
- *Mare liberum* and *De iure belli ac pacis* are later: their tables against this edition are its incoming links (step 6).
- Not in the collection: Vázquez, Victoria, Covarruvias, the canonists, the Bible, the Greek authors.

## Step 1: transcription (2026-12-16)

`texts/grotius-de-jure-praedae-1605/HAM68.json`, 359 scans; method and checks in its README. First reading by Claude Sonnet (16 batches), second reading of 101 pages by Claude Opus (10 batches): 96 corrections. Words neither OCR has: 0.6%. Hamaker's errata are applied in the edition (`tools/transcription/ham68_data.py`).

## Step 2: units and English (2026-12-16)

- `tools/transcription/ham68_data.py` builds the units from the transcription; `tools/convert_grotius_de_jure_praedae_1605.py` writes `text.json`. 322 units in 15 chapters plus Doc; 1,465 notes of Grotius; 191 units with side notes. Seven notes without a call (scans 52, 53, 71, 257, 296) stand with the unit that holds the last line of their page.
- English: `tools/transcription/en_extract_praedae.py` reads Liberty Fund's PDF (Greek font decoded; folio marks, side labels, note calls and notes dropped); `en_align_praedae.py` aligns each chapter, divides the English among the units, and aligns each unit again. 320 units, 3,103 groups, 1,947 one to one. II.4 and II.9 have no English of their own.
- Checks: `check_edition.js` OK, `check_links.js` OK.

## Steps 3–7 (2026-12-16)

- Reuse (`tools/transcription/praedae_segments.py`, `praedae_shared.py`, `praedae_merge.py`): shared word runs and stems near citations; every row read by Claude Sonnet. Cicero 47, Seneca 48, Digest 30, Codex 3 (128 rows).
- The same tools build the tables of *Mare liberum* (base `ml`: against this edition, Cicero, Seneca, the Digest) and of *De iure belli ac pacis* (base `jbp`: against this edition and *Mare liberum*).
- Divergences (`tools/transcription/praedae_div.py`): *Mare liberum* against this edition, none; *De iure belli ac pacis* against it, 37.
- English realigned: verse lines joined; names, numbers and Greek words count in the alignment. Translation flags 77; glosses 256.
- Checks: `check_edition.js` OK for the three editions; `check_links.js` OK.
- Cost (both editions, steps 1–7; `tools/agent_cost.py`): 27.8M agent tokens with cache reads, $51.82. Transcription 9.8M ($17.34), second reading 10.1M ($19.55), reuse check 2.4M ($3.55), divergences 2.8M ($7.15), flags 2.4M ($3.60), glosses 0.3M ($0.63).

## Checklist

- [x] 0. Witness: base print, scans, check copies, manuscript, Liberty Fund's text
- [x] 1. Transcription and QC against the hOCR
- [x] 2. Units, ids; English layer
- [x] 3. Sources: from Grotius's citations
- [x] 4. Reuse passes
- [x] 5. Divergences (none here; *De iure belli ac pacis* 1.2 holds those against this work)
- [x] 6. Incoming links (Grotius 1646, *Mare liberum*)
- [x] 7. Build; glosses; translation flags; catalogue; checks; changelog
- [x] Cost: agent calls and tokens per step

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 77 flags read, 40 kept, 21 revised, 16 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/grotius-de-jure-praedae-1605/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_praedae.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
