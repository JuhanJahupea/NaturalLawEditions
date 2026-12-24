# Plan: Heineccius, *Elementa iuris naturae et gentium* (Halle 1738)

Rank 6 of `docs/NLEC_PLAN.md`, series no. 29. Edition id `heineccius-elementa-1738`. Text id and siglum of the transcription: `heineccius-elementa-1738`, HEI38.

## Step 0: the base

Choice: the first edition, Halle 1738 (Orphanotropheum), "Elementa iuris naturae et gentium, commoda auditoribus methodo adornata", octavo.

Options:

1. Halle 1738, the first edition. Chosen. Turnbull's English (London 1741), which Liberty Fund prints, translates it (Liberty Fund, "A Note on the Text"). Three copies are on archive.org.
2. A later Halle edition (at least four followed, the Liberty Fund introduction says). Not chosen: no English follows it, and Heineccius died in 1741.
3. The *Opera* (Geneva 1744–48; Venice 1743). Not chosen: posthumous collected editions.

## Witness

- Copy: Getty Research Institute, scanned by the Internet Archive at 400 ppi, archive.org [gottlheineccii00hein](https://archive.org/details/gottlheineccii00hein), 644 pages, OCR.
- Scans: 5 title; 7–16 dedication to Prince Frederick of Denmark (dated Halle, 15 October 1737); 17–32 preface "CANDIDO LECTORI" (pp. I–XVI); 33–36 table of chapters; 37 Liber I (p. 1) to 612. Liber I "Ius naturae" in 15 chapters; Liber II "Ius gentium" in 10 chapters from scan 382 (p. 346). §§ numbered in Roman numerals through each book. Notes ("scholia", mark *) follow the § they belong to, in smaller type. Summaries stand in the outer margin.
- Left out: 613–635, the index of things and words; covers and blanks.
- Second copies, for bad pages only: Naples (Google scan, archive.org bub_gb_QeiUgZDCT_4C, 638 pages) and Florence (Google scan, bub_gb_Moy5ApmTQ70C, 644 pages).

## English

- Liberty Fund 2008: *A Methodical System of Universal Law: Or, the Laws of Nature and Nations, with Supplements and a Discourse by George Turnbull*, ed. Thomas Ahnert and Peter Schröder. Turnbull's English of 1741 from the Latin of 1738. Book I §§ 1–417, Book II §§ 1–231. PDF: OLL title 2305 (`Heineccius_UniversalLaw1545_LFeBk.pdf`, 712 pp.).
- Left out of the layer: Turnbull's dedication and preface (his own, not Heineccius's), his "Remarks" and supplements after the chapters, his *Discourse*, and the editors' introduction and notes. Heineccius's notes are translated in Turnbull's notes; the layer aligns the § text.

## Sources the collection holds

- Grotius, *De iure belli ac pacis* 1646 (JBP46, Latin) and Barbeyrac's French (GRO24).
- Pufendorf, *De officio* 1673 (OFF73, Latin); Barbeyrac's French of the *De jure naturae et gentium* (PUF34) and of *De officio* (DEV56).
- Cicero and Seneca (Latin, rank 5 sources).

## Checklist

- [x] 0. Witness: Halle 1738, Getty copy; second copies; English PDF found.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`), QC against the OCR, second reading of a sample, the worst pages and the Greek (Claude Opus). Done 2026-12-09: `texts/heineccius-elementa-1738/`, 608 Getty scans and 2 Naples scans (pp. 190–191, missing from the Getty copy), 338 pages read twice, 1,044 corrections; see its README.
- [x] 2. Units: dedication, preface, Liber, Caput, § (I.1 = Liber I, § 1; §§ run through each book); notes; English layer; gold set. Done 2026-12-09. Units: 650 (Ded, Praef.1, I.1–417, II.1–231), numbered by place; 241 §§ print another numeral (listed in the README). Version 1.0 built with the English layer (`tools/transcription/en_align_hei.py`). Gold set by script (`tools/transcription/hei_shared.py`, `work/hei_reuse/gold.json`): 231 mentions of Grotius (87), Pufendorf (54), Cicero (52) and Seneca (38).
- [x] 3. Sources: JBP46, OFF73, Cicero, Seneca; PUF34 for divergences. Done 2026-12-09: all in the collection. Pufendorf's *De iure naturae et gentium* exists only in Barbeyrac's French (PUF34): it serves the divergences, not the Latin reuse pass.
- [x] 4. Reuse: Latin against Latin. Done 2026-12-09: 132 rows (Grotius 47, *De officio* 15, Cicero 41, Seneca 29; 106 match, 26 possible). Step S: shared word runs, 166 candidates; step F: stems near the mentions no S row covers, 10 candidates. Claude Sonnet read 148 and dropped 44. 92 of the 231 mentions have a row in the same §.
- [x] 5. Divergences: Grotius and Pufendorf. Done 2026-12-09: 47 in 41 §§ (Grotius 26, PUF34 13, OFF73 8; diverges 29, partly 18). Claude Sonnet screened 158 pairs from citations and reuse rows; Claude Opus read 55 and rejected 8. Among them: I.14 (natural law without God, against Grotius Prol. 11), I.22 (no voluntary law of nations, against Grotius II.8.1), I.75 (sociality not the principle, against Pufendorf II.3.15).
- [x] 6. Incoming links: none. No table points to a Heineccius text.
- [x] 7. Build; English layer and flags; glosses (Greek); catalogue; checks; changelog. Done 2026-12-09: version 1.1. Translation flags: 115 in 107 units, Claude Sonnet (`tools/transcription/en_flags.py --chars 70000`). Glosses: 376 Greek passages, Claude Sonnet. The catalogue lists the edition and its four reuse tables. `check_edition.js` OK for this edition, Grotius 1646 and *De officio* 1673; `check_links.js` reports only the 40 duplicate Wolff row ids it reported before.
- [x] Cost: agent calls and tokens per step (below).

## Open

In `docs/OPEN_PROBLEMS.md`; lists in `open.json`.

## Costs (measured)

`python3 tools/agent_cost.py '<regex>' --since 2026-12-08`, API-equivalent prices. Tokens include cache reads. The three Opus verify agents stopped at the usage limit after writing their files; their last turns may be missing from the count.

| Step | Agents | Tokens | Cost |
|---|---|---|---|
| 1. Transcription pilot (Claude Sonnet) | 1 | 0.09M | $0.24 |
| 1. Transcription, 608 Getty scans (Claude Sonnet, `lean-reader`) | 38 | 13.36M | $26.36 |
| 1. Transcription, 2 Naples scans (Claude Sonnet) | 1 | 0.05M | $0.09 |
| 1. Second reading, 338 pages (Claude Opus, `lean-reader`) | 57 | 23.65M | $51.70 |
| 4. Reuse check (Claude Sonnet) | 2 | 0.53M | $0.64 |
| 5. Divergence screen (Claude Sonnet) | 5 | 0.74M | $1.26 |
| 5. Divergence verify (Claude Opus) | 4 | 0.34M | $3.10 |
| 7. Translation flags (Claude Sonnet) | 6 | 1.13M | $2.06 |
| 7. Glosses (Claude Sonnet) | 2 | 0.36M | $0.64 |
| 2–7. Units, English layer, reuse by script, build | main loop | — | — |
| Total | 116 | 40.25M | $86.09 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 115 flags read, 77 kept, 21 revised, 17 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/heineccius-elementa-1738/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_hei.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.

## Cross-references and the printed numerals (2026-12-24)

- The print's § numerals run off the place in 241 §§ of both books. The units number by place, as Turnbull's English of 1741. Heineccius's cross-references, "(§. LXIII, 2.)", cite the printed numerals. The test: the statement number after the numeral ("2" in "LXIII, 2.") stands in only one of two §§, the § that prints the numeral or the § of that place, in 168 references; in 162 it is the § that prints the numeral.
- `tools/transcription/hei38_data.py` builds the concordance and the links. The run of a numeral: the printed value, except a lone misprint inside a run (the §§ before and after it run on), which takes the run's number (I.284, I.334, I.363, II.169, II.224). A numeral that two §§ could mean goes to the one where the statement number stands; else to the run. A numeral that no § of its book prints goes to the other book where its statement number stands there. Each reference becomes `<a class="xr" href="#ID">` in the data html and an `xr` span in `text.json`.
- Result: 1,031 references (842 in the text, 189 in the notes), 1,030 linked; one not (II.203, note: "CCXXXXV" is no numeral of Liber II). The converter writes `provenance/numerals.json`: every § with its printed numeral and its run, and the 61 references that need a look (unlinked, ambiguous, other book, statement not found).
- Each § lists the §§ that cite it ("cited at" in the viewer).
- Check against the English: of 244 references in the text where the place and the printed numeral differ, Turnbull's English gives the place number in 201, both in 8, the printed number in 6, neither in 29.
- Pending (J16 of `work/open_problems/TRIAGE.md`): the marks of doubt and the corrupt Greek read on the Getty and Naples images; reuse and divergences against Pufendorf's *De iure naturae et gentium* in the Latin of 1688 (`pufendorf-de-jure-naturae-1688`), with citation rows for the places Heineccius cites. Scripts and batches are ready: `tools/transcription/hei_crops.py`, `hei_shared.py --src DJN`, `hei_merge.py --src DJN`, `hei_cite.py`, `hei_div.py --djn`.
