# Plan: Bellarmine, *De laicis* and the *Tractatus de potestate summi pontificis* against Barclay

Rank 23 of `docs/NLEC_PLAN.md`, series no. 34. Liberty Fund prints: Robert Bellarmine, *On Temporal and Spiritual Authority*, ed. and trans. Stefania Tutino (Indianapolis: Liberty Fund, 2012). Its contents (Project MUSE table of contents; the Online Library of Liberty XML, title 2788): *On Laymen or Secular People* (chapters 1–22); *On the Temporal Power of the Pope. Against William Barclay* (preface, chapters 1–42, epilogue); *On the Primary Duty of the Supreme Pontiff*. Two editions of the collection:

| Edition | Text | Base | Siglum | Scans |
|---|---|---|---|---|
| `bellarmine-de-laicis-1620` | *De laicis sive saecularibus* (*Controversiae*, tom. II, controversy III, book III) | Paris: Billaine, 1620 | LAI20 | 270–295 |
| `bellarmine-de-potestate-1610` | *Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium* | Rome: Zannetti, 1610 | POT10 | 3–284 |

## Step 0: the base (2026-12-22)

Liberty Fund's copy text (Tutino, "Notes on the Translation"): *De laicis* and the *Tractatus* from the *Opera omnia*, ed. J. Fèvre (Paris: Vivès, 1870–74); the memorandum to Clement VIII from Le Bachelet's *Auctarium Bellarminianum* (Paris 1913) and the manuscripts. In *De laicis* Tutino sets in italic the passages Bellarmine added by hand in 1608 to a copy of the Venice edition of 1599 (APUG 1363–1366), which later editions print.

*De laicis*. Candidates on archive.org:
- Ingolstadt: Sartorius, 1588, *Primi tomi pars altera*, the first print (`ARes14206`, Seville copy; *De laicis* cols. 629–700). Bellarmine revised the *Controversiae* after it.
- Venice 1599, "editio ultima, ab ipso Auctore aucta et recognita" (`bub_gb_qJrRFGGyVPcC`, Rome copy, tom. II). The edition Bellarmine oversaw and the one he corrected by hand in 1608. Small scan (1576 × 2500), show-through.
- Paris: Pierre Billaine, 1620, tom. II, "editio plurimis locis aucta et emendata, ex correctorio libello nuper ab Auctore Romae vulgato" (`bub_gb_ro9lq_bPMkEC`, Rome copy; *De laicis* cols. 505–556, scans 270–295). The text of 1599 with the corrections Bellarmine printed in his *Recognitio* (Rome 1607; Ingolstadt 1608, which adds a *Correctorium errorum* of the Venice edition). Clear scan (2500 × 4180). It lacks the handwritten additions of 1608: the passage Tutino italicizes in chapter 11 (note 101, "These passages demonstrate sufficiently ... scorn the majesty of God") is not in it (col. 512).
- The posthumous editions (Venice 1721, 1726, 1728) and the *Opera omnia* (Naples 1856–62; Paris 1870–74) carry the handwritten additions.

Base: Paris 1620. It is the last text printed in Bellarmine's lifetime with his own corrections, it is complete for the scope, and its scan is the clearest of the lifetime prints. The handwritten additions of 1608 are not in it; the English layer shows them where Tutino marks them.

*Tractatus*. The first edition, Rome: Bartholomaeus Zannettus, 1610, printed under Bellarmine's eye; the Cologne reprints (Gualtherus 1610, "recens ad exemplar Romanum impressus"; *Opera*, tom. VII, 1617) follow it. Four Rome copies are on archive.org (all Rome, Biblioteca Nazionale Centrale): `bub_gb_wuzv2tJkZEQC` (largest scan, but the inner margin is cut off on the rectos), `bub_gb_SAPwFvAuMVMC` (full margins, clean), `bub_gb_GUhBIKgobWIC`, `bub_gb_IdIL1UdSNBEC` (grey, show-through). Base: `bub_gb_SAPwFvAuMVMC`. Scans: 3 title; 4 the imprimatur; 5–281 the text (pp. 3–277: the preface, the testimonies of writers by nation, chapters I–XLII); 282–284 "Index capitum huius operis". The page numbers run two ahead of the leaves by p. 277 (misnumbering or a duplicated leaf: step 1 checks). `bub_gb_IdIL1UdSNBEC` stands in for a lost or damaged page.

*De officio primario summi pontificis*. Printed first by Le Bachelet, *Auctarium Bellarminianum* (Paris: Beauchesne, 1913). No copy is on archive.org; Gallica and HathiTrust refuse this session. Not in this rank. The edition can be added when a scan is supplied.

## English

The Online Library of Liberty XML, title 2788 (`Bellarmine_1607.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2788/`), saved in `work/bellarmine/oll/` with the PDF. Tutino's introduction, notes on the translation, biographical notes, footnotes, index of works and bibliography are left out. Her square brackets (corrected quotations and references) stay as printed. She takes the Bible in English from the King James Version.

## Pipeline

- LAI20: full-size leaves in `work/scans/full/LAI20`; `tools/transcription/crop_quarters.py` cuts each page into four images (column and half) in `work/scans/img/LAI20`.
- POT10: `tools/transcription/fetch_pages.py bub_gb_SAPwFvAuMVMC POT10 3 284` into `work/scans/img/POT10`.
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_BEL.md`, a pilot of each, then batches. QC against archive.org's OCR; a second reading by Claude Opus.
- Units: *De laicis* by chapter (Tit, C.1 … C.22); the *Tractatus* by the title, the preface, the testimonies of each nation, and chapter (Tit, Imp, Praef, Test.1 …, C.1 … C.42, Index).

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's copy text
- [ ] 1. Transcription and second reader; QC report
- [ ] 2. Units, ids, title pages; English layer
- [ ] 3. Sources
- [ ] 4. Reuse passes; incoming links
- [ ] 5. Divergences
- [ ] 6. Glosses
- [ ] 7. Changelog, catalogue, checks, PR
