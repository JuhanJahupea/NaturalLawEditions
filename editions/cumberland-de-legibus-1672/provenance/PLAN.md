# Plan: Cumberland, *De legibus naturae disquisitio philosophica* (London 1672)

Rank 7 of `docs/NLEC_PLAN.md`, series no. 16. Edition id `cumberland-de-legibus-1672`. Text id and siglum of the transcription: `cumberland-de-legibus-1672`, CUM72.

## Step 0: the base

Choice: the first edition, London 1672 (E. Flesher for Nathaniel Hooke), quarto. Imprimatur of Samuel Parker, 25 July 1671.

Options:

1. London 1672, the first edition. Chosen. The only edition printed in Cumberland's lifetime under his name and from his manuscript. Maxwell (1727) and Barbeyrac (1744) translate it. Its errata leaf blames the copyist and the printer.
2. Lübeck 1683. Not chosen: a reprint. Maxwell's preface says the later editions did not correct the faults of the first "but in the last greatly increas'd" them.
3. Dublin 1720. Not chosen: a posthumous reprint. Not collated.
4. Barbeyrac's French (Amsterdam 1744, CUM44 in the collection). Not chosen: a translation with Barbeyrac's notes and his own redivisions.

## Witness

- Copy: Robbins Collection, UC Berkeley, scanned by the Internet Archive at 400 ppi, archive.org [delegibusnaturae00cumb](https://archive.org/details/delegibusnaturae00cumb), 466 page images in the PDF, OCR (poor: long s read as f).
- Scans: 8 imprimatur; 9 title; 11–17 dedication to Sir Orlando Bridgeman, Lord Keeper (signed R. C.); 19–23 "Alloquium ad Lectorem" (signed H. B., Hezekiah Burton); 25–36 "Contenta", a summary of each chapter by §; 37 Caput I (p. 1) to 457 (p. 421, "FINIS"); 458 errata. Chapters: I De natura rerum (p. 1), II De natura humana et recta ratione (p. 70), III De bono naturali (p. 161), IV De dictaminibus practicis (p. 172), V De lege naturae ejusque obligatione (p. 185), VI, VII De origine dominii et virtutum moralium (p. 336), VIII, IX Consectaria (p. 380). §§ numbered in Roman numerals through each chapter. No footnotes; a few marginal citations.
- The Berkeley copy lacks the Prolegomena. Supplied from the University of Michigan copy (Google scan, archive.org [delegibusnatura00cumbgoog](https://archive.org/details/delegibusnatura00cumbgoog), 497 pages), scans 35–71: "PROLEGOMENA", 37 unnumbered pages in italic, §§ in Roman numerals, between the Contenta and Caput I. Siglum of that part: CUM72M.
- Left out: covers, bookplates, blanks.
- Third copy, for bad pages only: EEBO microfilm, archive.org bim_early-english-books-1641-1700_de-legibus-natur_cumberland-richard_1672 (491 images).

## English

- Liberty Fund 2005: *A Treatise of the Laws of Nature*, ed. Jon Parkin, prints John Maxwell's English of 1727. OLL title 1353. OLL refused every request on 2026-12-09 (HTTP 403). No TCP text exists.
- Source of the layer instead: Maxwell's first printing, London 1727, the text Liberty Fund reprints. Copy: York University Libraries, archive.org [treatiseoflawsof00cumbuoft](https://archive.org/details/treatiseoflawsof00cumbuoft), 812 page images. Its OCR is poor (long s, marginal summaries run into the text). It is transcribed from the images like the Latin (siglum MAX27), scans 205–585: "The Contents" (205–213), "The Introduction" (= Prolegomena, 214–), Chapters I–IX.
- Left out of the layer: Maxwell's dedication to Lord Carteret, his preface and his introductory essays (scans 9–204), his footnotes and marginal summaries, his two appendices (587–), the analysis and the index. Maxwell did not translate the dedication or Burton's Alloquium; those units have no English.
- Maxwell says he redivided Cumberland's paragraphs and corrected the printer's errors. The layer aligns by §.

## Sources the collection holds

- Grotius, *De iure belli ac pacis* 1646 (JBP46, Latin) and Barbeyrac's French (GRO24).
- Cicero and Seneca (Latin).
- Barbeyrac's French of this book (CUM44, archive.org text in chunks). The Burlamaqui 1747 table cites it 17 times.
- Not in the collection: Hobbes (*De cive*, *Leviathan*), Cumberland's chief opponent; Selden; Sharrock; Descartes; Henry More. Pufendorf's *De officio* (1673) and *De iure naturae* (1672) came out after or with this book.

## Checklist

- [x] 0. Witness: London 1672, Berkeley copy; Prolegomena from the Michigan copy; English from Maxwell 1727 (York copy).
- [x] 1. Transcription (Claude Sonnet, `lean-reader`): CUM72 (Berkeley scans 8–458), CUM72M (Michigan scans 35–71), MAX27 (York scans 205–585, text only). QC against the OCR; second reading (Claude Opus) of the worst Latin pages only. Done 2026-12-10: `texts/cumberland-de-legibus-1672/`, 448 Berkeley scans, 37 Michigan scans, 381 Maxwell scans; 153 Latin pages read twice, 393 corrections; see its README. Two states of the last Contenta page: Berkeley has the catchword "CAPUT" and no Prolegomena, Michigan "PROLEG." and the Prolegomena. Michigan scans 58–59 repeat 56–57.
- [x] 2. Units: dedication, Alloquium, Contenta, Prolegomena §§, Caput, § (I.1 = Caput I, § 1); English layer from MAX27; gold set of citations. Done 2026-12-10. Units: 229 (Ded, Allo.1–5, Prol.1–30, I–IX by printed §); the Contenta are not units. Version 1.0 built with the English layer (`tools/transcription/en_align_cum.py`; Maxwell's renumbered §§ aligned as blocks). Gold set by script (`tools/transcription/cum_shared.py`, `work/cum_reuse/gold.json`): 20 mentions of Cicero (12), Grotius (7) and Seneca (1).
- [x] 3. Sources: JBP46, Cicero, Seneca. Done 2026-12-10: all in the collection.
- [x] 4. Reuse: Latin against Latin (Grotius, Cicero, Seneca). Done 2026-12-10: 8 rows (Grotius 2, Cicero 3, Seneca 3; 6 match, 2 possible). Step S: 24 candidates; step F: 3. Claude Sonnet read all 27 and dropped 19. 6 of the 20 mentions have a row in the same §.
- [x] 5. Divergences: Grotius. Done 2026-12-10: 2, both partly (Prol.1 against Prol. 41, the method of proof; VII.5 against II.2.2, the ground of property). Claude Sonnet screened 71 pairs (citations, reuse rows, Prol.1 by hand, 60 by vocabulary); Claude Opus read 5 and kept 2.
- [x] 6. Incoming links: the Burlamaqui 1747 rows that cite CUM44 pages, if the CUM44 chunks can be placed in Cumberland's chapters and §§. Done 2026-12-10: the table has 19 rows; 11 placed by hand on Latin §§ (`tools/transcription/cum44_map.py`, read by `tools/link_editions.py`). 4 stand on Barbeyrac's preliminary discourse, 1 on his note; 3 quote phrases too short to place.
- [x] 7. Build; English flags; glosses (Greek); catalogue; checks; changelog. Done 2026-12-10: version 1.1. Translation flags: 109 in 83 units, Claude Sonnet (`tools/transcription/en_flags.py --chars 70000`). Maxwell's remarks after Chapters I–V, which the first English layer carried at the end of I.35, II.30, III.4, IV.4 and V.58, are cut; those §§ were checked again. Glosses: 80 Greek passages, Claude Sonnet. The catalogue lists the edition and its three reuse tables. `check_edition.js` OK; `check_links.js` reports only the 40 duplicate Wolff row ids it reported before.
- [x] Cost: agent calls and tokens per step (below).

## Open

In `docs/OPEN_PROBLEMS.md`; lists in `open.json`.

## Costs (measured)

`python3 tools/agent_cost.py '<regex>' --since 2026-12-09`, API-equivalent prices. Tokens include cache reads.

| Step | Agents | Tokens | Cost |
|---|---|---|---|
| 0. Search for the OLL files (Claude Haiku) | 1 | 0.01M | $0.00 |
| 1. Transcription pilot (Claude Sonnet) | 1 | 0.10M | $0.35 |
| 1. Transcription, 448 Berkeley scans (Claude Sonnet, `lean-reader`) | 28 | 10.60M | $16.68 |
| 1. Transcription, 37 Michigan scans (Claude Sonnet) | 3 | 1.09M | $1.80 |
| 1. Transcription, 381 Maxwell scans (Claude Sonnet; batches 50–53 stopped at a content filter or the usage limit and were read again) | 33 | 6.48M | $14.21 |
| 1. Second reading, 153 Latin pages (Claude Opus, `lean-reader`) | 20 | 10.74M | $20.39 |
| 4. Reuse check (Claude Sonnet) | 1 | 0.12M | $0.14 |
| 5. Divergence screen (Claude Sonnet) | 3 | 1.28M | $1.21 |
| 5. Divergence verify (Claude Opus) | 1 | 0.09M | $0.47 |
| 7. Translation flags (Claude Sonnet) | 9 | 3.23M | $3.84 |
| 7. Glosses (Claude Sonnet) | 1 | 0.07M | $0.11 |
| 1–7. Units, English layer, reuse by script, scans 331–332, incoming links, build | main loop | — | — |
| Total | 101 | 33.81M | $59.19 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 109 flags read, 54 kept, 11 revised, 44 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/cumberland-de-legibus-1672/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_cum.py` rebuilds the layer from the layer as it stands: since 2026-12-24 it writes the sentence on the second reading into the description itself, keeps the flags of a unit whose pairs do not change, and moves each other flag to the new pair that holds both its phrases (a flag that no pair holds is dropped and printed). A rebuild keeps the second reading.

## Open problems, J17 (2026-12-24)

- Alignment (open problem 32.5): Maxwell begins seven §§ elsewhere than the Latin (II.12/13, V.51/52, V.57/58, VI.6/7, VIII.11/12, IX.1/2, Latin IX.8 / his IX § 9). That English goes with the Latin § it translates (`MOVES` in `tools/transcription/en_align_cum.py`). II.24, V.20, V.51, V.56, V.58, VI.6, VI.7 and VIII.11 are aligned by hand (`HAND`): first words of the Latin and the English of each group. Groups 2,869 → 2,883; one to one 2,125 → 2,200; Latin only 50 → 12; English only 36 → 20. Found by a scan for a unit that ends with Latin alone next to one that begins with English alone. The 108 new pairs in 13 units have not been read for flags.
- Maxwell's transcription: 23 catchwords that the readers also set at the end of the last body line, found while realigning V.20, removed by `tools/transcription/fix_max27.py` and checked against the archive.org hOCR (`work/cum_hires/max27_hocr/`); `tools/transcription/export_tr.py cumberland-de-legibus-1672 MAX27` writes the repository file.
- Incoming links (32.9): rows 1113 (II.18) and 1149 (V.18) placed by the djvu text of the 1744 print (`work/cum44_dl/traitphilosophi00cumbgoog/djvu.txt`, archive.org); 1120 stands in Barbeyrac's note (r) on V.21. `tools/transcription/cum44_map.py`, then `python3 tools/link_editions.py --to cumberland-barbeyrac-1744`.
- Done in 1.4 (2026-12-28), with readers:
  - Marks of doubt and Maxwell's scans 331–332 (32.3, 32.4) and the Greek of II.24 and V.13 (32.10). `tools/transcription/cum_doubt_batch.py` places each mark; `tools/transcription/cum_crops.py` cuts line crops from full-resolution archive.org images (the Latin on a second copy: Michigan for the Berkeley pages, the EEBO film for the Michigan Prolegomena). Claude Opus read them (`tools/transcription/DOUBT_CHECK_PROMPT_CUM.md`). The readings go into the transcription by `fix_cum72.py` and `fix_max27.py`, then `export_tr.py` and the build. Left open: the errata mark on scan 458 and 6 marks on Maxwell pp. 155–156 (a tear; one open copy). `tools/transcription/jbp_open.py` writes the list.
  - Citation rows for the mentions without one (32.7): `tools/transcription/cum_cite.py batch|merge` (Claude Sonnet, `CITE_PROMPT_CUM.md`); the three places given from memory are checked by the script against `work/latlib/segments.json`. `tools/transcription/cum_merge.py` writes step C into the passes, then the converter and `tools/link_editions.py --to grotius-de-jure-belli-1646` (keep only the Cumberland table: the run also rewrites other editions' tables against Grotius).
  - Divergence screen of every § with English (32.8): `cum_div.py screen work/cum_div/screen2 8 --all --skip work/cum_div/screen --min 0.14` (Claude Sonnet), `cum_div.py verify work/cum_div/screen2 work/cum_div/verify2 0.4 --skip work/cum_div/verify` (Claude Opus), `cum_div.py write work/cum_div/verify,work/cum_div/verify2 2026-12-28 --write`, then the converter.
  - Flags on the 106 new pairs: Claude Sonnet, then Claude Opus (a driver around `tools/transcription/flags_second.py` merge_edition, flags only, so that the version and the description are not written twice). The sentence on it is in `en_align_cum.py`.
- Cost: 17 reader agents (Claude Sonnet 9: flags 1, citations 1, divergence screen 7; Claude Opus 8: flags 1, crops 3, divergence verify 4). Token counts were not reported to this job. The plan and the commands: `work/open_problems/RESUME_J17.md`.
