# Plan: Grotius, *De iure belli ac pacis* (Amsterdam 1646)

Rank 5 of `docs/NLEC_PLAN.md`, series no. 14. Edition id `grotius-de-jure-belli-1646`. Text id and siglum of the transcription: `grotius-de-jure-belli-1646`, JBP46.

## Step 0: the base

Choice: the Amsterdam edition of 1646 (Johannes Blaeu), "Editio nova cum Annotatis Auctoris, ex postrema ejus ante obitum cura multo nunc auctior", octavo.

Options:

1. Paris 1625 (Nicolas Buon), the first edition. Not chosen. It lacks the annotations Grotius added in 1642 and his later changes. No scan was found on archive.org.
2. Amsterdam 1631 (Blaeu), the second edition, revised by Grotius. The Brill edition of 1939 (B. J. A. de Kanter-van Hettinga Tromp) reproduces it mainly, with variants of 1625, 1632, 1642 and 1646. Not chosen: it lacks the annotations. A scan exists (archive.org bub_gb_VIRn0A4gKxwC).
3. Amsterdam 1646. Chosen. It is the last text Grotius revised (he died in 1645), with his annotations. Barbeyrac's French of 1724 (GRO24, in the collection) translates this text with the annotations. Liberty Fund's English (1738) translates Barbeyrac. The Carnegie edition of 1913 reproduces the 1646 printing.

## Witness

- Copy: Biblioteca Nazionale di Napoli, Google scan, archive.org [bub_gb_9GTcjhD3wRgC](https://archive.org/details/bub_gb_9GTcjhD3wRgC), 743 PDF pages at about 1640 × 2500 px, OCR.
- Scans: 9 title; 11–14 dedication to Louis XIII; 15–32 Prolegomena with their annotations; 33 Liber I (p. 1) to 681 (p. 610, "FINIS Librorum de Iure Belli ac Pacis"). Each chapter ends with Grotius's annotations ("Annotata ad Caput …").
- Left out: 682 (a passage from Joinville's life of Saint Louis), 683–691 (the printer's note and Grotius's annotations on the Epistle to Philemon), 692–735 (the index of loci and the index of things), covers and blanks.
- Second copy: University of Michigan, Google scan, archive.org hvgonisgrotiide00grotgoog, 777 pages at 645 × 1157 px. Same edition. For bad pages only.

## English

- Liberty Fund 2005: *The Rights of War and Peace*, ed. Richard Tuck, 3 vols. The English of 1738 from Barbeyrac's French of 1724, with Barbeyrac's notes. PDFs: OLL titles 1425, 1947 and 1427 (`1032-01_LFeBk.pdf` 432 pp., `1032-02` 808 pp., `1032-03` 816 pp.).
- Tuck's introduction and notes, and his translation of the 1625 Prolegomena passages, stay out of the layer. Grotius's and Barbeyrac's notes are period text.

## Sources the collection holds

- Barbeyrac's French (GRO24): the same work, 996 §§ and the Prolegomena in 64. It maps the Latin to the French and the English, and through it the collection's reuse tables that point to GRO24 reach the Latin.
- Cicero and Seneca (Latin Library texts) and the Digest, book I: sources Grotius quotes.

## Checklist

- [x] 0. Witness: Amsterdam 1646, Naples copy; second copy; English PDFs found.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`), QC against the OCR, second reading of sample, worst and Greek pages (Claude Opus). Done 2026-12-08: `texts/grotius-de-jure-belli-1646/`, 673 scans, 385 pages read twice, 5,164 corrections; see its README.
- [x] 2. Units by Liber, Caput, § (I.1.1); dedication, Prolegomena; annotations; gold set: Grotius's citations of Cicero and Seneca. Done 2026-12-08. Units: 1,058 (Ded, Prol.0–62, 3 book and 56 chapter headings, 997 §§); version 1.0 built with the English layer (`tools/transcription/en_align_jbp.py`). Gold set by script (`tools/transcription/jbp_shared.py`, `work/jbp_reuse/gold.json`): 517 mentions of Cicero or Seneca in the text, annotations and marginal citations; 205 name a work.
- [x] 3. Sources: GRO24, Cicero, Seneca, Digest I. Done 2026-12-08: Cicero and Seneca from the Perseus Digital Library (TEI, CC BY-SA 4.0) and The Latin Library (De legibus, Seneca's Dialogi and Naturales quaestiones), 1.49M words in 18,148 sections (`tools/transcription/latin_sources.py --fetch`; not kept in the repository). The Digest is not used: Grotius's legal citations name titles and laws, which the reuse pass does not read.
- [x] 4. Reuse: Cicero and Seneca (Latin against Latin). Done 2026-12-08: 424 rows (Cicero 196, Seneca 228; 420 match, 4 possible). Step S: shared word runs, 424 candidates, 403 kept; step F: near the mentions no S row covers, word stems against the named work, 25 candidates, 21 kept. Claude Sonnet read every F row, every S row under eight matched words and 40 others; it dropped 21 S rows (stock phrases of four to six words) and 4 F rows, and none of the 40 longer rows. The kept rows cover 145 of the 205 mentions that name a work and 218 of the 312 that name none.
- [x] 5. Divergences: none. Decided 2026-12-08: the rows of step 4 are Grotius's quotations of authorities he cites in support; the collection holds none of the works he argues against (Vitoria, Gentili, Suárez, Molina). Barbeyrac's French translates the text: its differences are the English flags' matter, not a divergence.
- [x] 6. Incoming links: the tables that point to GRO24. Done 2026-12-08: `link_editions.py` links 1,941 of their 2,585 rows to the Latin § that GRO24 translates (`tools/transcription/jbp_map.py`). Rows on Barbeyrac's notes and preface get none.
- [x] 7. Build; English layer and flags; glosses (Greek); catalogue; checks; changelog. Done 2026-12-08: version 1.1. Translation flags: 211 in 178 units, Claude Sonnet, in batches of about 70,000 characters (`tools/transcription/en_flags.py --chars`). Glosses: 2,021 Greek passages (`tools/transcription/jbp_gloss.py`), Claude Sonnet. The catalogue lists the edition and the Cicero and Seneca texts. `check_edition.js` OK; `check_links.js` reports only the 40 duplicate Wolff row ids it reported before.
- [x] Cost: agent calls and tokens per step (below).

## Open

Archived 2026-12-09 in `docs/OPEN_PROBLEMS.md`; lists in `open.json`.

## Costs (measured)

`python3 tools/agent_cost.py '<regex>' --since 2026-12-08`, API-equivalent prices. Tokens include cache reads.

| Step | Agents | Tokens | Cost |
|---|---|---|---|
| 1. Transcription pilot (Claude Sonnet) | 1 | 0.13M | $0.47 |
| 1. Transcription, 673 scans (Claude Sonnet, `lean-reader`) | 34 | 34.93M | $54.26 |
| 1. Second reading, 385 pages (Claude Opus, `lean-reader`; some batches run twice) | 62 | 44.29M | $148.68 |
| 2. § starts of the Prolegomena and paragraph starts (Claude Sonnet) | 2 | 0.40M | $0.45 |
| 4. Reuse check (Claude Sonnet) | 4 | 0.47M | $0.74 |
| 7. Translation flags (Claude Sonnet) | 17 | 4.87M | $6.89 |
| 7. Glosses (Claude Sonnet) | 8 | 3.18M | $4.43 |
| 2–7. Units, English layer, sources, reuse by script, map, build | main loop | — | — |
| Total (agents) | 128 | 88.26M | $215.92 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 211 flags read, 116 kept, 41 revised, 54 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/grotius-de-jure-belli-1646/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_jbp.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
