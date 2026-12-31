# Plan: Bellarmine, *De laicis* and the *Tractatus de potestate summi pontificis* against Barclay

Rank 23 of `docs/NLEC_PLAN.md`, series no. 34. Liberty Fund prints: Robert Bellarmine, *On Temporal and Spiritual Authority*, ed. and trans. Stefania Tutino (Indianapolis: Liberty Fund, 2012). Its contents (Project MUSE table of contents; the Online Library of Liberty XML, title 2788): *On Laymen or Secular People* (chapters 1–22); *On the Temporal Power of the Pope. Against William Barclay* (preface, chapters 1–42, epilogue); *On the Primary Duty of the Supreme Pontiff*. Two editions of the collection:

| Edition | Text | Base | Siglum | Scans |
|---|---|---|---|---|
| `bellarmine-de-laicis-1620` | *De laicis sive saecularibus* (*Controversiae*, tom. II, controversy III, book III) | Paris: Billaine, 1620 | LAI20 | 270–295 |
| `bellarmine-de-potestate-1610` | *Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium* | Rome: Zannetti, 1610 | POT10 | 3–284 |

## Step 0: the base (2026-12-22)

Liberty Fund's copy text (Tutino, "Notes on the Translation"): *De laicis* and the *Tractatus* from the *Opera omnia*, ed. J. Fèvre (Paris: Vivès, 1870–74); the memorandum to Clement VIII from Le Bachelet's *Auctarium Bellarminianum* (Paris 1913) and the manuscripts. In *De laicis* Tutino sets in italic the passages Bellarmine added by hand in 1608 to a copy of the Venice edition of 1599 (APUG 1363–1366), which later editions print.

*De laicis*. Candidates on archive.org:
- Ingolstadt: Sartorius, 1588, *Primi tomi pars altera* (`ARes14206`, Seville copy; *De laicis* cols. 629–700). Its title page reads "Editio secunda" (read on the image, 2026-12-31): the second edition of the tome, not the first print. The first edition was not looked for. Bellarmine revised the *Controversiae* after it.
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

## Step 1: transcription (2026-12-22)

- LAI20: 26 pages, each cut into four images. A pilot, then 6 batches of Claude Sonnet; Claude Opus read every page again (7 batches, 452 corrections). The scan cuts off the last letters of the right column on some pages; the second reader supplied 87 of them from Ingolstadt 1588 (`ARes14206`), where the visible letters agree. Column 528 is printed "518". The three Hebrew words of coll. 507–508 are set left to right; the transcription gives them in Hebrew order. The archive.org OCR of this copy is very poor (shingle median 0.19).
- POT10: 282 pages. A pilot, then 24 batches; Claude Opus read the 280 pages of text again (20 batches, 680 corrections). The page numbers run two ahead of the scans because scans 184–185 repeat pp. 180–181. p. 184 is printed "182", p. 262 "261". The errata (scan 284) list 16 corrections; two of them correct misprints the first reader had silently put right ("lineat", "sex"), which were restored.
- `texts/bellarmine-de-laicis-1620/README.md`, `texts/bellarmine-de-potestate-1610/README.md`.

## Step 2: units and English (2026-12-22)

- Units: the print's paragraphs within each chapter, a paragraph under 300 characters joined to the next (`tools/transcription/bel_data.py`). The *Tractatus* also has Tit, Imp, Praef, S1–S6 (the testimonies by nation and of the councils), Epil and Ind. 253 and 472 units.
- English: Tutino's translation, from the OLL XML, aligned by sentence within each unit (`tools/transcription/en_align_bel.py`): unit boundaries are moved to the nearest English paragraph start that shares a name or a number with the unit's first Latin sentence. Tutino translates the Vivès text, which carries the handwritten additions of 1608: four of them (her notes name APUG 1364, coll. 460, 473–474, 496, 504) are flagged as additions in *De laicis* III.8, XI.11, XX.18, XXII.19. Known misalignments: *Tractatus* III.13; *De laicis* XIX.3, XXII.14, XXII.21.

## Steps 3–4: sources and reuse (2026-12-22)

- Sources: the texts the collection already holds: Aquinas's *Summa theologiae* (the questions cut for Suárez), Cicero, Seneca and the Roman law. Bellarmine cites Scripture, the Fathers, the councils, canon law and the scholastics, which the collection does not hold.
- Reuse by `tools/transcription/suarez_shared.py` (bases lai, pot, dfib, trvb, jbpb) and `suarez_merge.py`, every candidate read by Claude Sonnet. *De laicis*: Aquinas 38, Cicero 1. *Tractatus*: *De laicis* 32, Aquinas 37, Cicero 2, Digest 2, Codex 1. Eleven rows of the *Tractatus* against *De laicis* are verses of Scripture both works quote; they were set to possible by hand.
- Incoming: Suárez's *Defensio fidei* (POT 10, LAI 1) and *De triplici virtute* (LAI 5, POT 4); Grotius's *De iure belli ac pacis* 1646 (LAI 15, POT 7). The three converters were run again; only the new tables, the catalogue and the families of `edition.json` changed.

## Steps 5–6: divergences and glosses (2026-12-22)

- Divergences by `tools/transcription/suarez_div.py` (Claude Sonnet screen, Claude Opus verify): *De laicis* against Aquinas 2 (partly); the *Tractatus* against *De laicis* 1 and against Aquinas 1 (partly).
- Glosses: 10 and 3 Greek and Hebrew passages, translated in `tools/transcription/bel_glosses.py`.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's copy text
- [x] 1. Transcription and second reader; QC report
- [x] 2. Units, ids, title pages; English layer
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR

## Second reading of the translation flags (2026-12-24)

- The flags, set by tools/transcription/en_align_bel.py from the translator's notes, were read by Claude Opus: 4 flags read, 4 kept, 0 revised, 0 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/bellarmine-de-laicis-1620/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_bel.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading, and it sets the addition flags again from the translator's notes. A rebuild would undo the second reading.

## Changes layers and open problems (2026-12-31)

- A fault of `tools/transcription/bel_data.py` was found and fixed: the join of a short last paragraph wrote over the paragraph before the one it joined. *De laicis* II.6 and XXI.17 and the *Tractatus* XLI.3 were lost, and the unit after each repeated the start of the text before it. The three paragraphs are restored; unit ids are unchanged.
- English: the four known misalignments (*Tractatus* III.13; *De laicis* XIX.3, XXII.14, XXII.21) are fixed by unit boundaries set in `tools/transcription/en_align_bel.py` (START). It now keeps the sentence on the second reading of the flags.
- Changes layers (`tools/transcription/bel_changes.py`): *De laicis* against Ingolstadt 1588 (`ARes14206`, "Editio secunda", coll. 628–694; `changes-1588`) and Vivès t. III (`operaomnia03bell_0`, pp. 4–48; `changes-1870`); the *Tractatus* against Vivès t. XII (`operaomnia12bell`, pp. 1–114; `changes-1870`). Two OCRs of each print (archive.org's and Tesseract's) are collated with the text. Round 1: Claude Sonnet reads on crops of the print the places no script settles; Claude Opus reads every passage one print has more or less, a third of the other places and a sample of the places the script took for OCR errors. Round 2: Claude Opus reads the places where both OCRs read the same other words. Round 3: Claude Opus reads the places taken for OCR errors where both OCRs read the same difference, and a sample of 15 of the rest. Round 4: Claude Opus reads every other place taken for OCR errors in the two Vivès volumes (15 and 119). Each reading is compared with the text by one rule in the script. Not read: 782 places of the 1588 print taken for OCR errors; a sample of 24 of them gave 2 differences.
- Checked on the images of Paris 1620 and Rome 1610 (2026-12-31): six readings where 1588 or Vivès differs and the text might be wrong ("mulieribus", "prædicantur", "per occidens accidantur", "libro 1.", and the *Tractatus*'s two "qua"). All six are as printed.
- The *Tractatus* divides two words at a page end without a hyphen, as the catchword shows ("conſan" / "guini-", p. 218; "Triden" / "tinum,", p. 244). `bel_data.py` (PAGEJOIN) joins them as it joins a line-end hyphen. The unit lengths do not change.
- Open problem 23.3: the three other Paris 1620 copies on archive.org (`bub_gb_WHtBVsdQlYYC`, tom. I; `bub_gb_sgPYoqULmXQC`, tom. III; `bub_gb_Pwb42lHL_aUC`, tom. IV) lack tom. II, so none holds *De laicis*. The 87 supplied letters and the 34 marks of doubt are read in Venice 1599 (`bub_gb_qJrRFGGyVPcC`), the text Paris 1620 follows (`tools/transcription/bel_j25.py`).
- Build order, for each volume (LAI20, POT10): `bel_data.py <VOL> work/bellarmine/<vol>_data.json`; `bel_edition.py <VOL> <data>`; `tools/convert_bellarmine.py <VOL> <data>` (a data file without marks: it writes text.json and leaves the changes layers out); then once `python3 -I tools/transcription/bel_changes.py layer --write` (the layers, and their marks in the data files); then `convert_bellarmine.py` again for each volume (it reads the marks back and asserts they match the layers); last `en_align_bel.py <VOL>`. The reading rounds (`bel_changes.py leaves`, `fetch`, `tess`, `collate`, `read`, `round2`, `round3`, `round4`) are done; their crops, inputs and readings are in `work/bellarmine/changes/read/` (git-ignored).
