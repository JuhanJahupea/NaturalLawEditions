# Plan: Pufendorf, *De jure naturae et gentium libri octo* (Amsterdam 1688)

The title Liberty Fund announced (`docs/NLEC_PLAN.md`, "The series"): Pufendorf, *The Law of Nature and Nations*, Kennett's translation of 1749 with Barbeyrac's notes. Item 5 of "Before the first book" names the Latin as a shared source; the collection held Barbeyrac's French only (`texts/pufendorf-barbeyrac-1734`). Edition id `pufendorf-de-jure-naturae-1688`. Siglum of the transcription: DJN88. Work folder `work/djng/`; script prefix `djn_`. The English layer (Kennett) is built in parallel by a second builder (`work/djng_en/`, `ken_` scripts, `layers/english.json`, `provenance/english_*`).

## Step 0: the base (2026-12-23)

Rule: the most authoritative, complete text; the author's last revision is preferred.

Choice: Amsterdam 1688, "Editio ultima, auctior multo, et emendatior", Amstelodami, apud Andream ab Hoogenhuysen. It reprints the text of the second edition (Frankfurt 1684) with both of Pufendorf's prefaces. Copy: the photographic facsimile in the Carnegie *Classics of International Law* (Oxford 1934, vol. I), made from the British Museum copy; scanned by the Digital Library of India from the Kansas City Public Library copy, archive.org [in.ernet.dli.2015.88506](https://archive.org/details/in.ernet.dli.2015.88506).

What the prints say about the revision:

- The preface of 1684 ("Præfatio alteri editioni præmissa", reprinted in 1688, scan 76): "Habes heic alteram editionem operis nostri ... quarta amplius parte auctiorem". And: "stat sententia eidem ne verbum quidem deinceps addere, ne inanes sumtus faciendi ansam præbeam amatoribus horum studiorum, pluribus codicibus diversarum editionum emendis." Pufendorf declares the 1684 text final.
- Barbeyrac's preface (`texts/pufendorf-barbeyrac-1734`, scan 138): Pufendorf had the work reprinted at Frankfurt in 1684, "augmenté de plus d'un quart".
- Barbeyrac's preface, note (h) (scan 148): he translated from Amsterdam 1688 with the first edition before him; he calls the first edition "la plus correcte de toutes" and the Dutch editions "les moins correctes de toutes".
- The Carnegie translators, C. H. and W. A. Oldfather (vol. II, translators' preface), translated from "the one-volume Amsterdam edition of 1688". Their vol. I prints a list "Errata in the Edition of 1688" (pp. 937–954) and an appendix of the Greek quotations (pp. 955–1002).
- Walter Simons (Carnegie vol. II, introduction, pp. 58a–59a) based his summary on Frankfurt 1694 (Knoch, typis Joannis Wustii, "Editio nova, auctior multo, et emendatior"), which he calls the last edition that appeared during the author's life, "which he himself revised and introduced with a special preface". He lists the editions 1672, 1684, 1688, 1692, 1694, 1698, 1699, 1704, 1706, 1715, 1716, 1744 (twice), 1759.
- The 1706 Frankfurt reprint by the same publisher (Knoch) carries the preface of 1672, the preface of 1684 and Hertius's preface. It has no third preface by Pufendorf. Hertius says he cleared the text of many errors and kept it whole.

Options:

1. Lund 1672, the first edition (Londini Scanorum, sumtibus Adami Junghans, imprimebat Vitus Haberegger). Two scans on archive.org with OCR: [samuelispufendor1672pufe](https://archive.org/details/samuelispufendor1672pufe) (Boston Public Library, John Adams's copy, 1272 images) and [bub_gb_Ol--xbKCeeMC](https://archive.org/details/bub_gb_Ol--xbKCeeMC) (Naples, 1282 images). Complete. Not the author's last revision: the 1684 edition adds more than a quarter. Not chosen. Check text for the 1684 additions.
2. Frankfurt 1684, the second edition, Pufendorf's revision. No scan reachable: archive.org has none, and the sites that refuse automated requests are not used. Not chosen for want of a scan. Its text reaches the edition through 1688.
3. Amsterdam 1688. Lifetime reprint of the 1684 text with both prefaces. Reachable as the Carnegie facsimile (DLI scan, 600 ppi, black and white, free). The base of Barbeyrac's French and of the Carnegie English. Chosen.
4. Frankfurt 1694. Simons calls it revised by the author, with a special preface. No scan reachable; the claim cannot be checked here. Not chosen. Unsure case: if a scan of 1694 becomes reachable, its preface and a sample collation decide whether it carries changes by Pufendorf.
5. Frankfurt 1706, with the notes of J. N. Hertius, [bub_gb_eLx22JS4RcAC](https://archive.org/details/bub_gb_eLx22JS4RcAC) (Rome, 928 images, OCR). Posthumous; the text corrected by an editor. Not chosen. Check text.
6. Frankfurt and Leipzig 1744, ed. G. Mascov, with Hertius's and Barbeyrac's notes (many copies on archive.org). Posthumous. Not chosen.

Reasons for 1688: it carries the 1684 revision, which Pufendorf declared final; it is the latest lifetime print with a reachable scan; Barbeyrac and the Carnegie translators used it, so the French and the modern English point to it. Its known weakness is its misprints (Barbeyrac's judgment, the Carnegie errata). The transcription keeps them as printed. The errata list and the 1706 and 1672 readings serve the QC and a later variants layer.

## Witness

- Copy: Carnegie facsimile, vol. I, archive.org in.ernet.dli.2015.88506. The item's PDF (`dli88506.pdf`) holds 1090 bitonal page images, 3418 x 5256 px, 600 ppi; PDF page = leaf + 1. Downloaded to `work/djng/ia/in.ernet.dli.2015.88506/` with the djvu OCR.
- Leaves: 0–73 Carnegie matter (Scott's preface, contents, Simons's introduction; left out); 74 title of 1688; 75 blank; 76–77 the preface of 1684 ("PRÆFATIO Alteri Editioni præmissa. LECTORI BENEVOLO S.", italic); 78–81 the preface of 1672 ("LECTORI BENEVOLO S. P."); 82–1009 the text, pp. 1–928 (page = leaf − 81), ending "FINIS. SOLI DEO GLORIA."; 1010–1011 "INDEX CAPITUM" (pp. 929–930); 1012–1017 "INDEX RERUM" (pp. 931–936; not transcribed); 1018–1035 Carnegie errata; 1036–1083 Carnegie appendix of Greek quotations; 1084–1089 series list and library leaves.
- Scans to transcribe: 938 (leaves 74–1011): 8 front pages (one blank), 928 text pages, 2 pages of the Index capitum.
- Layout: about 49 lines a page. No side notes, no footnotes; citations in the text, often in italics. Greek quotations. Running heads "LIBRI n." (even pages) and "CAPUT n." (odd pages). Each chapter: heading, title, a numbered summary in two columns, § 1 with a decorated initial and no number, then "§. 2." … Catchwords and signatures.
- Reading images: `tools/transcription/djn_crop.py` cuts each leaf to the type area and splits it at the gap between two lines nearest the middle; halves scaled by 0.55 to grayscale JPEG, `work/djng/img/p<NNNN>a.jpg` and `p<NNNN>b.jpg` (boxes in `img/clips.json`). On 7 leaves (645, 679, 735, 789, 881, 931, 968) no clear gap was found; there the halves overlap by about one line.
- Misprints seen: running head of p. 552 (leaf 633) "CAPUT XII." for "LIBRI V.". Page numbers misprinted: 478 as "458" (scan 559), 591 as "561" (672), 613 as "913" (694), 621 as "921" (702), 776 as "766" (857), 909 as "809" (990). Unnumbered pages carry the number in brackets.
- OCR witness for QC: `work/djng/ocr/dli88506.json` (`tools/transcription/djn_ocr.py`, per leaf). It is never a text source.

## Check texts

- Frankfurt 1706 (Hertius), archive.org bub_gb_eLx22JS4RcAC: a second witness of the 1684 text. OCR per leaf in `work/djng/ocr/rome1706.json`.
- Lund 1672, archive.org samuelispufendor1672pufe: the first edition. OCR per leaf in `work/djng/ocr/bpl1672.json`. For doubtful readings, and for a later 1672/1688 variants layer that marks the 1684 additions. The 1688 print does not mark them.
- The Carnegie "Errata in the Edition of 1688" (leaves 1018–1035): a list of the 1688 misprints. A QC aid; its text does not enter the edition. The Carnegie appendix of Greek quotations: a reading aid for the Greek; its text does not enter the edition.

## English

- Liberty Fund's copy text is Kennett's English, 5th edition, London 1749 (with Barbeyrac's notes). The editors' introductions and notes stay out.
- The English layer is the second builder's work. It aligns Kennett to the units below.
- Kennett's preface (as printed in 1749) names no Latin edition. Which Latin he translated (first edition Oxford 1703) is not known.

## Units

- `Tit` (title page); `Praef2` (the preface of 1684, "alteri editioni præmissa"); `Praef1` (the preface of 1672); `I.0.0` … `VIII.0.0` (book headings); `I.1.0` … (chapter heading and title); `I.1.1` … `VIII.12.9` (the §§); `Index` (Index capitum). Book in Roman figures, chapter and § in Arabic: `II.3.14`.
- Chapters: I 9, II 6, III 9, IV 13, V 13, VI 3, VII 9, VIII 12 (74).
- The §§ are numbered in sequence within the chapter. Where the print misnumbers a §, the unit keeps the sequence number and the printed number is kept as `printedNo` in `work/djng/data.json`: IV.3.6 (printed "§. 7.", scan 442), V.3.6 ("§. 9.", 565), VII.1.11 ("§. 12.", 739), VIII.3.23 ("§. 33.", 903).
- VIII.5.6 begins inside a line (scan 955). The words before its number go to VIII.5.5.
- The chapter summary: item n becomes the side title (`margin`) of § n, as in Grotius 1646 (`jbp46_data.py`). Items printed in one line are split. Two items are misnumbered in the print (VII.1, item 2 printed "1"; VIII.6, item 23 printed "13"). They are renumbered in sequence. All 1005 §§ have a side title.
- "FINIS. SOLI DEO GLORIA." stays with VIII.12.9.
- The Index rerum (from scan 1011, line 32) is not transcribed into the units.
- The 1684 additions are not marked in 1688. A later collation against 1672 gives them as a layer.
- The unit list for the English builder: `work/djng/units.json` (id, kind, page, scan, the first twelve words, the side title).

## Sources (step 3)

From the citations in the 1688 OCR (counts are lower bounds; the italic OCR is poor). Most cited: the Digest (about 300), Seneca (150), Cicero (134), Grotius (130), Hobbes (117), Scripture (90), Plutarch (78), Plato (73), Diodorus (53), Selden (52), Xenophon (50), Tacitus (50), Cumberland (35), Aristotle (31), Horace, Ovid, Polybius, Homer, Herodotus, Philo, Charron, Strabo, the Codex, Augustine, Gellius, Euripides, Athenaeus, Libanius, Procopius.

- In the collection: Grotius (`grotius-de-jure-belli-1646`), Cumberland (`cumberland-de-legibus-1672`), Pufendorf's *Elementa* (`pufendorf-elementorum-1672`), Cicero, Seneca, the Digest, the Codex, the Institutes, Tacitus, Caesar, Aquinas (Latin texts).
- Not in the collection: Hobbes's *De cive* and *Leviathan* (the collection holds *Humane Nature*, English, only), Selden, the Greek authors, Scripture, Charron, Montaigne, Bodin, Ziegler.

## Incoming links

- The reuse tables that point to Barbeyrac's French (`texts/pufendorf-barbeyrac-1734`): Vattel 1773 (2125 rows), Burlamaqui's *Droit politique* (886), *De officio* (775), Burlamaqui 1747 (587), Vattel's *Essai* (127), Bayle (2), Hutcheson's *Passions* (1). Their loci ("Liv. II ch. III § 23") are matched to the Latin units by the map of Step 6; the rows carry the link since 1.1 (Step 8).
- *De officio* (`pufendorf-de-officio-1673`) is Pufendorf's own abridgment of this work.

## Reading text (step 1, 2026-12-23)

- The page files (`texts/pufendorf-de-jure-naturae-1688/DJN88.json`, `work/djng/tr/DJN88/`) keep the print's forms: long s, ligatures, accents, the line breaks and the catchwords.
- The space before punctuation: the print sets a space before ; : ? and !. The readers differ on it. The data step (`djn_data.py`) removes the space before , . ; : ? and ! everywhere and sets one after , ; : and after . ? ! before a letter. The second reader's changes that only move such a space (1887) were dropped.
- The italic long-s ligature: the readers wrote it "ß" or "ſs". The page files have "ſs" everywhere (126 places changed). The reading text has "ss".
- The reading text: long s becomes s; ȣ becomes ου; ϛ becomes στ; τ̃ (the abbreviation) becomes τῶν; Unicode NFC. æ, œ, j, v, the accents and "q;" stay as printed.
- A stop the print sets at the head of a page ("accusatur | , quod") goes before the page break, with no space (12 places). No space follows a page break.
- Misprints of 1688 stay as printed. The Carnegie errata serve as a check aid only.

## Step 1: transcription and second reading (2026-12-23)

- First reading: Claude Sonnet, 938 scans, `TRANSCRIBE_PROMPT_DJN.md`. Kept in `work/djng/tr/DJN88_first/`.
- Second reading: Claude Opus, 78 logs (`work/djng/tr/DJN88_check/djn00.json` … `djn77.json`), `CHECK_PROMPT_DJN.md`. Applied by `djn_apply_check.py`: 583 changes (word 157, long s 148, punctuation 82, accent 79, Greek 53, italic 29, tilde 7, hyphen 3, marker 1, other 24). 1887 spacing-only changes dropped. 3 changes did not apply.
- Doubts: 145 marks of doubt and doubtful readings. 103 settled by the page image (`look.py` crops at 600 ppi), the 1706 and 1672 OCR and the sources cited; 110 changes in `SETTLE` (`djn_data.py`), each found once in its page. 42 marks of doubt remained, mostly figures of citations. They went to the slips batches; 17 remain (Slips).
- Readings checked on the image and kept as printed: Sextus (scan 212), alieujus (134, a misprint), cum (145), eum (171), motuum (183, unresolved), nulli (371), foro (372), duri (482), c. 23 (851), ego (1001).
- QC (`djn_qc.py`, `work/djng/qc.json`): no scan missing. All 74 chapters have as many §§ as summary items. Character agreement per page with the witness OCR (median): the DLI OCR of the same scan 0.59, Frankfurt 1706 0.70, Lund 1672 0.62. 24 catchword mismatches and 69 running-head mismatches checked; the running heads do not enter the text.

## Step 2: units (2026-12-23)

- `djn_data.py` writes `work/djng/data.json`: 1091 units (title 1, front 2, headings 82, §§ 1005, Index capitum 1). No duplicate ids. 852 page breaks, 214 paragraph marks.
- Gold set: the mentions of Grotius (515), Cumberland (38), Cicero (210), Seneca (167) and the Digest (508) in the text (`work/djng/reuse/gold.json`), with the reuse rows that cover them.

## Step 3: sources (2026-12-23)

- Searched: Grotius 1646, Cumberland 1672, the *Elementorum* 1672 (editions of the collection); Cicero and Seneca (`work/latlib/segments.json`); the Digest, Code and Institutes (`work/latlib/justinian.json`); Aquinas, *Summa theologiae* (`work/latlib/aquinas.json`).
- Not searched: Hobbes. The collection holds no Latin Hobbes. Tacitus and Caesar exist only as two partial pages in `work/kames_tracts/latin/`; not searched.

## Step 4: reuse passes (2026-12-23)

- `djn_shared.py`: rare word 4-grams (at most 3 segments of all sources), word alignment, runs of four matched words or more with three content words. A Grotius, Cumberland or *Elementorum* row gives way to a classical or legal row on the same words (135 rows). 2254 candidate rows on 691 units.
- Second reading: Claude Opus read 1116 rows (every row under eight words, every Grotius or Cumberland row under twelve, 40 others) in 38 batches, `work/djng/reuse/check/kNNN.txt`, prompt `LEAN_CHECK_PROMPT_DJN.md`. Verdicts: keep 690, weak 125 (written as possible), drop 301. A verdict follows its row by unit, source, locus and passage, so a rerun of `djn_shared.py` keeps it.
- Rows no reader read take a rule by length: 12 words or more with coverage 0.9 match 0.9; 10 or more match 0.8; 7 to 9 match 0.65; 5 to 6 match 0.55 near a mention of the source, else possible 0.4; 4 words possible 0.35 near a mention, else left out. 1138 rows.
- `djn_merge.py write`: 1953 rows (1828 match, 125 possible). *Elementorum* 838, Grotius 568, Cicero 246, Seneca 139, Cumberland 74, Digest 73, Institutes 13, Code 1, Aquinas 1.
- Run again after the slips (2026-12-23): the same 1953 rows; no verdict lost its row.

## Step 5: divergences (2026-12-23)

- `djn_div.py screen`: 360 citations of Grotius placed by book, chapter and § ("d. l." takes the chapter last cited in the same chapter). VIII.3.14 cites "l. 2. c. 30. §. 19." in both 1688 copies; Grotius's book II has 26 chapters; the screen takes II.20. Three cited §§ do not exist in the 1646 edition (II.1.32, II.3.20, II.23.47).
- 502 §§, 740 pairs, 56 batches, `work/djng/div/screen/in/dNNN.txt`, prompt `LEAN_DIV_SCREEN_PROMPT_DJN.md`, Claude Sonnet. It flagged 179 pairs. Claude Opus read them in 30 batches (`work/djng/div/verify/`, prompt `LEAN_DIV_VERIFY_PROMPT_DJN.md`).
- `djn_div.py write`: 167 items (partly 105, diverges 62; severity 3: 38, 2: 98, 1: 31); 12 rejected. `passes/divergences-grotius-de-jure-belli-1646.json`; the converter writes `layers/divergences.json`.

## Step 6: incoming links (2026-12-23)

- `djn_puf34_map.py` writes `work/djng/puf34_map.json`: Barbeyrac's 1000 §§ mapped to the Latin. Same numbers in 72 chapters. III.5 and VIII.4 differ only because the French transcription's § marks stop early. VIII.6 and VIII.7 are aligned by the side titles. Latin §§ without a French §: VIII.6.15, VIII.6.17, VIII.6.19, VIII.7.9, VIII.7.13.
- Rows of other editions that point to Barbeyrac by §: 3446 mapped (Vattel 1773 1575, *De officio* 775, Burlamaqui's *Droit politique* 679, Burlamaqui 1747 351, Vattel's *Essai* 65, Hutcheson's *Passions* 1). 1009 rows point to Barbeyrac's notes; 48 to his preface or title. The tables of other editions are not changed.

## Step 7: build (2026-12-23)

- `djn_export.py` writes `texts/pufendorf-de-jure-naturae-1688/DJN88.json`. `djn_edition.py` writes `edition.json` (version 1.0; layers english, divergences, glosses). `tools/convert_pufendorf_de_jure_naturae_1688.py work/djng/data.json` writes `text.json`, the reuse tables and the catalogue entry. Order: converter, `djn_edition.py`, converter.
- `CHANGELOG.md`: version 1.0.
- Checks on http://localhost:8000/ (2026-12-23): `check_links.js` OK (220 tables, 20096 rows, 7211 link targets). `check_edition.js`: units, pages, reuse rows and divergence items agree; it reports "en spans" in 39 units (OPEN_PROBLEMS).
- Viewer screenshot with the English panel of I.1 § 3 open: `work/djng/shot_en_I.1.3.png` (`work/djng/shot.js`). No console error.

## Slips (2026-12-23)

- Two readings looked for slips in 87 batches (`work/djng/slips/batch_NN.json`, prompt `SLIPS_PROMPT_DJN.md`, with the 42 marks of doubt): Claude Sonnet (`out_NN.json`), then Claude Opus (`out2_NN.json`). 2825 proposals.
- `djn_slipcheck.py prepare` placed each proposal on its page line. It settled by machine where it could. The Carnegie errata list the transcribed word as printed and the proposal as the correction: 470, kept as printed. The OCR of the same scan reads the transcribed word: 625, kept. The OCR reads the proposed word: 6, corrected. The OCR decides no Greek, accent, long s or f, spacing or stop, and no pair of letters that worn type, the OCR and the transcription all confuse.
- The other 1703 went to image checks: a crop of the printed line with the lines round it, 43 batches (`work/djng/slipcheck/in/cNNN`), prompt `SLIPCHECK_PROMPT_DJN.md`, Claude Opus. The 79 items the reader could not find or was unsure of were cropped again, wider, and read again by Claude Opus (3 batches, `in2/eNNN`); the second verdict replaces the first. Verdicts: the print has the transcribed reading 1614, the proposal 69, neither 20.
- `djn_slipcheck.py apply --write` writes the corrections into `djn_data.py` (SLIPS, after SETTLE; 103 entries, each found once in its page): 6 by the OCR, 65 image verdicts "new", 18 "neither" with the reader's reading, and 14 στ ligatures transcribed as ς that no reader proposed (crops looked at by the builder; the image reader had found the same habit in 10 proposed places). Where a figure is not printed, the reading text shows what is printed: II.2.8 "Cic. Off. injurias", II.3.10 "l..", IV.2.2 "prælect..", IV.8.7 "l. 1.", V.4.7 "§..", VII.7.7 "l..", VIII.3.16 "l.".
- 4 "new" verdicts were stops set at the head of a page. The data step now joins every such stop to the word before (12 places).
- Unit ids and the unit list did not change. The text of 90 units changed.
- After the slips: `djn_shared.py`, `djn_merge.py write`, `djn_div.py write` and `djn_gloss.py merge` were run again. 38 Greek runs with a gloss changed; the merge puts each gloss on the corrected run (all 1043 kept).

## Readings kept as printed

- 2710 readings: `provenance/kept_as_printed.json` (key, unit, printed, proposed, kind, basis, note). The list is too long for this file. By basis: the Carnegie errata 470, the OCR 625, the image 1615 (1614 verdicts and VIII.3.4 "deterere", looked at by the builder). By kind: letter 2264, Greek 175, split 140, joined 96, shifted 17, doubt 10, hyphen 8.
- Each is a misprint of 1688 or a proposal the print does not bear out. Examples: VII.7.4 "logissimum" (the errata: longissimum), VIII.11.2 "Torquinii", IV.4.6 "hise", III.8.5 "liberos" (proposed: libertos).
- Some SLIPS correct the transcription to a misprint of the print: II.3.9 "ἕ, τι" (for ὅ τι), IV.2.7 "Interviisset" (for Intervenisset), VIII.1.1 "corum" (for coram), VIII.3.4 "caluminę" (for calumniæ).
- Open (`open` in the same file): 21. 17 proposals gave no reading. 2 quote words not in the text (II.6.6 "primævè communionis", VI.1.35 "ȣ̔ γυνὴ"). 2 "neither" verdicts without a sure reading: IV.3.4 "commodo" (the reader reads com-/mudo, the u perhaps a damaged o), V.7.9 "Deut 2[3?]" (the reader reads 21).

## Glosses

- 1043 Greek runs in 12 batches, `work/djng/gloss/in/gNNN.txt`, prompt `GLOSS_PROMPT_DJN.md`, Claude Sonnet. `djn_gloss.py merge` writes `layers/glosses.json`: 1043 glosses, 657 name a source (109 sources dropped: the first word of the source is not in the run's context), 125 carry a note.


## English layer (Kennett 1749)

- Source: Kennett's translation, The Law of Nature and Nations, fifth edition, London 1749 (ECCO film on archive.org), with
  Barbeyrac's notes. Books V and VIII are by Percivale and Itchiner (Kennett's preface). The builder's reports:
  `work/djng_en/PLAN.md`, `REPORT_A.md`, `REPORT_A2.md`.
- Transcription: 962 pages read by Claude Sonnet and checked by Claude Opus (`tools/transcription/ken_*`); QC against the OCR
  of the 1749 film and of the 1729 print (`work/djng_en/qc.json`).
- Files: `layers/english.json` (ken_align.py), `provenance/english_kennett.json` (ken_data.py). Rebuild: ken_apply_check.py,
  ken_data.py, ken_align.py, then ken_flags.py merge.
- Units: the English §§ go with the Latin §§ of the same number. The 1749 print has no § VIII in IV.12; its § VII is cut where
  the Latin § 8 begins. Book and chapter headings go with the Latin headings; the chapter headings also carry Kennett's
  CONTENTS (no Latin). Tit takes the 1749 title page. Praef2, Praef1 and Index have no English.
- Notes: the author's references (above the rule, lettered) and Barbeyrac's notes (below the rule, numbered), attached to the
  unit of their call and marked "Pufendorf" or "Barbeyrac". Barbeyrac's prefatory discourse, Kennett's preface, Barrow's
  dedication and the advertisement are in `work/djng_en/kennett_front.json`, not in the edition.
- edition.json: the layer entry is in REPORT_A2.md section 5.


## Step 8: incoming links in the other editions' tables (2026-12-24, version 1.1)

- The map and the row rule are in `tools/transcription/djn_map.py`; `tools/link_editions.py --to pufendorf-barbeyrac-1734` writes `repeats` (route `translation`) into the seven tables on Barbeyrac's French and `repeats` into their catalogue entries. The `--to` mode limits every step of the linker to those tables. A dry run on the whole collection, on a copy, rewrote 70 other tables (`toScore`, some `toUnit` and `repeats`; see `docs/OPEN_PROBLEMS.md`, Hutcheson's Latin editions) and gave three tables on PUF34 links to Bayle (below). Only the five tables with links changed; each changed only by `repeats` on the linked rows and a `repeatsNote` header. `tools/transcription/djn_puf34_map.py` writes the report `work/djng/puf34_map.json`.
- The map corrects Step 6 in two chapters. Barbeyrac's notes: III.6 § 4 n. 1, "Ce paragraphe & le suivant sont transposez dans ma Traduction" (his §§ 4 and 5 are Latin §§ 5 and 4); VI.2 § 10 n. 1, "Celui-ci est le 11. le suivant, le 12. & le dernier, le 10.". VIII.6 § 15 n. 1 and VIII.7 § 9 n. 1 confirm the hand map of Step 6. With the map, the lengths of the French and Latin §§ go together in every chapter but five where Barbeyrac abridges (V.5, V.6, VI.1, VIII.2, VIII.5; VIII.2 § 3 has 223 letters of French for 3,637 of Latin).
- Row rule: a row links when its passage is Pufendorf's text (family P, no `sourcePart`) and its locus names a §. Rows on Barbeyrac's notes, his preface and the chapter titles get none.
- Loci: the row's locus was read from the § markers of the French transcription. The page was checked for the 3,414 rows on Pufendorf's text with a § locus: 3,348 passages stand in the § their locus names, 39 in another §, 27 were not found in the body (side titles and author's references; the locus is kept). The markers stop early in III.5 (after § 4), VIII.4 (after § 27) and VIII.6 (after § 19); two side titles stand on the next § (VIII.7). Of the 39: 33 rows are placed in the § where the passage stands (`repeats.locus`), 4 stand in Barbeyrac's § VIII.6.21 (no link, below), and in 2 the locus is right (a side title of the § it names).
- Barbeyrac's insertions from *De officio*: his § VIII.6.21 is *De officio* II.16.14 (note 1: the Latin § 24 only refers to Grotius), and his notes name 19 phrases, sentences or ends of §§ taken from *De officio* (one from the *Elementa*). A row gets no link when half or more of its passage stands in one of them: 25 rows (*De officio* 11, Vattel 10, Burlamaqui 1751 4). One more row (Burlamaqui 1747 row 3571) stands on Burlamaqui's chapter heading P2.12.0: `check_links.js` counts heading units as not shown, so it is left unlinked.
- Counts: linked 3,388 of 4,503 rows (Vattel 1773 1,549 of 2,125; *De officio* 764 of 775; Burlamaqui 1751 664 of 886; Burlamaqui 1747 350 of 587; *Essai* 61 of 127; Bayle 0 of 2; Hutcheson 0 of 1). They reach 690 of the 1,005 §§.
- The derived step of `link_editions.py` took Bayle's table against PUF34 (direction `derivative`: Barbeyrac's preface quotes Bayle) as a sign that PUF34 repeats Bayle, and matched the rows of every other table on PUF34 against Bayle's text: 11 rows (Burlamaqui 1747 3, Burlamaqui 1751 7, *Essai* 1) would have linked to Bayle, 6 of them on Pufendorf's text, by shared phrases. A translation of an edition (DEV56, GRO24, PUF34) is now left out of that step; the translation step sets its rows.
- Dating: `tools/source_dating.py`, *De officio* against PUF34: the note now says that the Latin of 1688 reprints Frankfurt 1684, so the passages later than *De officio* are the additions of 1684, and that most rows name the Latin §. Vattel, Burlamaqui and the *Essai* are later than 1688; Bayle's rows stand on Barbeyrac's preface (its dating note stands). Hutcheson's *Passions* (1728) is earlier than the printing of 1734 but later than Barbeyrac's first edition (1706); its one row is on a note and gets no link.
- Versions: this edition 1.1; Vattel 1773 1.25, Burlamaqui 1747 1.16, Burlamaqui 1751 1.2, *Essai* 1.5, *De officio* 1.3.
- Checks on http://localhost:8000/ (2026-12-24): `check_links.js` OK (220 tables, 20096 rows, 8604 link targets). `check_edition.js` OK for this edition (`work/djng/data.json`) and for *De officio* (`work/off73_data.json`). Screenshots: `work/djng/links/` (`shot_links.js`): Vattel's Préface p. 6 with row 6006 and its link "translates Pufendorf II.3 § 23"; the Latin § opened from it, its panel listing the Vattel and Burlamaqui rows "through Pufendorf 1734"; VIII.5 § 9 with rows of three editions. No console error.

## OPEN_PROBLEMS

- (Closed 1.3) The English layer's Latin spans were cut on the text before the slips and carried over by script. I.3.11, IV.8.11 and V.4.7 are now split afresh and aligned again; every flag quotes Latin that stands in its pair.
- Frankfurt 1694 is not checked. Simons calls it revised by the author. No scan is reachable here.
- (1.3) The 1684 changes are a variants layer, found by a collation with the OCR of Lund 1672 (untuned error 12%). The 1672 wording is given at 68 places only; single-word rewordings, the 768 places with Greek and the 115 at chapter headings were not compared. II.4.3 and II.4.16 (5 places) were not seen on the 1672 page.
- 15 marks of doubt remain (1.3: II.5.18 and III.6.11 settled): I.4.2, II.3.3 (two), II.3.7, II.5.17, III.1.7, III.5.8, III.7.3, IV.2.5 (two), IV.8.11, IV.9.7, V.7.9, VI.1.30, VIII.10.8. The 1688 print does not show the figure; the readings of 1672 and 1706 are listed under "Version 1.3".
- Readings applied with a doubt (read again in 1.3): I.2.4 "ταῖς" (1672 and 1706 read ταῖς; the 1688 mark cannot be told from τῶν), IV.1.13 "πλεονεξίας" (1672 reads it; 1688 may print πλεονεξία,), IV.6.13 "l. 2." and V.13.9 "1585" stay as applied: the images cannot tell. The others stand as read; VIII.5.1 now reads "transmitterè", with the grave the print sets.
- (Closed 1.3) The 14 στ ligatures were read again at full size: all are στ. IV.2.2 now reads "προστάττετε" and VIII.9.3 "προστάγματα".
- (Closed 1.3) Kennett follows Barbeyrac's order in VI.2 (his §§ X, XI, XII are Latin §§ 11, 12, 10). Each Latin § now stands with the English that translates it. In III.6, VIII.6 and VIII.7 Kennett follows the Latin (checked by content).
- Rows on Barbeyrac's chapter titles (5) have no Latin link: the locus names no §. Burlamaqui 1747 row 3571, on Burlamaqui's heading P2.12.0, has none either: `tools/check_links.js` counts heading units as not shown, while the viewer now shows a heading that has content. Once the check follows the viewer, the five rows can link to the Latin chapter headings (I.1.0 and so on) and row 3571 to II.3.21 (drop the heading rule in `djn_map.row`).
- The viewer does not show heading units: Kennett's chapter titles and CONTENTS are in the layer but not on screen (the Kennett builder's note).

## Checklist

- [x] 0. Witness: base text, scans, check texts (2026-12-23)
- [x] 1. Transcription (Claude Sonnet, `TRANSCRIBE_PROMPT_DJN.md`, `work/djng/batches.json`, 78 batches); second reading (Claude Opus, `CHECK_PROMPT_DJN.md`); QC report (2026-12-23)
- [x] 2. Units, ids, title pages; gold set (2026-12-23)
- [x] 3. Sources (2026-12-23)
- [x] 4. Reuse passes: rule and second reading (Claude Opus) (2026-12-23)
- [x] 5. Divergences: screen (Claude Sonnet), verify (Claude Opus) (2026-12-23)
- [x] 6. Incoming links (map Barbeyrac's §§ to the Latin, `work/djng/puf34_map.json`) (2026-12-23); the other editions' rows linked (Step 8, version 1.1, 2026-12-24)
- [x] 7. Build (version 1.0, 2026-12-23); `check_links.js` OK; `check_edition.js` open on the English spans
- [x] Slips: two readings, settled by the OCR, the errata and the images (2026-12-23)
- [x] Glosses (2026-12-23)
- [x] English layer (the Kennett builder, 2026-12-23)
- [x] The 1684 changes layer; the doubts and ligatures; Kennett's note calls; the VI.2 pairs; the remap of three units (version 1.3, 2026-12-28)
- [ ] Cost: not recorded here

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 2,069 flags read, 1,298 kept, 440 revised, 331 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/pufendorf-de-jure-naturae-1688/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/ken_align.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.

## Version 1.3 (2026-12-28): the 1684 changes, the doubts, Kennett's notes, the remap

### The 1684 changes (`layers/additions-1684.json`)

- Witness for the first edition: Lund 1672, the Boston Public Library copy (archive.org samuelispufendor1672pufe), its OCR (djvu.xml) and page images. Frankfurt 1706 (archive.org bub_gb_eLx22JS4RcAC) served as a check for the doubts.
- `tools/transcription/djn_1672.py`: `lines` (the OCR lines with their boxes, `work/djng/collate/lines_1672.json`), `collate` (the alignment), `layer` (the additions refined, `work/djng/collate/additions.json`, and the layer), `checks` and `checks2` (the boundary checks), `score`, `variants` (the 1672 wording), `relayer` (the layer again from additions.json). The method is in the script's header and in the layer's description.
- Readers. Round 1: Claude Opus read 38 candidates of the first pass on 1672 crops (`work/djng/collate/check/`): 17 right, 18 wrong edges, 3 not additions. The edge rules were made on them: the first sample now scores 33 of 38. Round 2: Claude Sonnet and Claude Opus read a fresh sample of 40 (`check2/`, prompt `ADDITIONS_CHECK_PROMPT_DJN.md`): 35 right, untuned (12% error). Wrong: B02 (II.4.13 holds 1672 text that 1684 moved), B06, B08, B21 and B28 (an edge a word or two off). Round 3: the 1672 wording at 68 places (`variants/`, prompt `VARIANTS_1672_PROMPT_DJN.md`), read by Claude Sonnet and Claude Opus: 46 different, 17 same, 5 not seen. The readings are in `djn_1672.py` (READ3), cleaned to whole words; runs that the machine cut at chance letter matches are one item. V0037, V0043, V0046 and V0049 were read further on the 1672 page by Claude Opus (the crops ended too soon).
- Result: 1,561 items (additions 1,519, whole §§ 15, changed 17, dropped 10). The additions cover 356,317 letters. 11 stretches (529 letters) were found elsewhere in 1672: moved, not added.
- Not compared: rewordings of a single word, the 768 places where 1688 has Greek, the 115 at chapter headings, the 4 at the 1672 chapter summaries. Not seen: V0023-V0027 (II.4.3, II.4.16), where the alignment met chance letters and the crops miss the place. II.4 is in effect a chapter new in 1684.

### The doubts (`djn_data.py`, DOUBTS)

- `tools/transcription/djn_doubts.py` stacked the 1688 crop (600 ppi) with the 1672 and 1706 pages at the place: 17 marks of doubt, 11 readings settled with a doubt, 14 στ ligatures. Claude Opus read them (`work/djng/doubts/out_1.json`, `out_2.json`).
- Applied: II.5.18 "l. 6." (1706: 6), III.6.11 "*Is*" (1672, 1706), IV.2.2 "προστάττετε", VIII.9.3 "προστάγματα", VIII.5.1 "tranſmitterè" (the grave as printed).
- The 15 marks left, with the other prints: I.4.2 "§. [?]" (1706 §. 2), II.3.3 "p. [?]40" (1672, 1706: 340) and "c. [?]" (1672, 1706: 3), II.3.7 "l. [?]" (1706 l. 2), II.5.17 "c. [?]" (neither print shows it), III.1.7 "l. 5[?]" (1672 l. 52, 1706 LII), III.5.8 "§. [?]" (1672, 1706: 6), III.7.3 "l. [?]0" (1672 l. 40), IV.2.5 "§. [?]" (1706 §. 2) and "Gorinch. [?]658" (neither print shows it), IV.8.11 "l 3[?]" (1706 XXXI), IV.9.7 "l. [?]" (1672 l. 3), V.7.9 "Deut 2[3?]" (1672 Deut. 23; 1706 XXIII), VI.1.30 "1[?]" (1672, 1706: 19), VIII.10.8 "des[?]tus" (1672 deſtitutus; the 1688 smudge is too narrow for it). The edition keeps the 1688 print, so the marks stay.
- The reuse rows, glosses and English spans of the five units were carried over the change: `tools/transcription/djn_remap.py` (7 Grotius rows), `djn_gloss.py merge work/djng/gloss 2026-12-23` (11 glosses; two Greek runs corrected), `djn_fr_remap.py` (4 units).

### English

- VI.2: `ken_data.py` ORDER pairs Kennett's §§ X, XI, XII with the Latin §§ 11, 12, 10. `ken_align.py` drops the flags of a unit paired anew (REPAIRED) and keeps the sentence on the second reading in the description. The new pairs were flagged by Claude Sonnet (`work/djng_en/flags_vi2/`) and read again by Claude Opus (`ken_flags.py second-merge --units VI.2.10,VI.2.11,VI.2.12 --dir work/djng_en/flags_vi2`): 16 read, 7 kept, 5 revised, 4 dropped.
- Note calls: `ken_notecheck.py` cropped the 11 pages; Claude Opus read them (`work/djng_en/notecheck/`). The answers are NOTEFIX in `ken_data.py`. Notes without a call 2, calls without a note 2 (`provenance/english_kennett.json`).
- Remap: `ken_align.py` splits I.3.11, IV.8.11 and V.4.7 afresh; 13 flags carried by their quotes. 1,746 flags.

### Checks

- Build order: `djn_data.py` (data.json without the layer marks), `djn_1672.py relayer --write` (the layer and its marks in data.json, as Millar's and Vattel's variants layers: `mil_collate.mark_data`), `djn_edition.py`, the converter (it checks the marks against the layer's items).
- Checks on http://127.0.0.1:8731/ (2026-12-28): `check_links.js` OK (220 tables, 20,107 rows, 8,613 link targets). `check_edition.js` OK for this edition (1,091 units) and for *De officio* (479 units). A screenshot of I.1 § 3 with the layer on shows the 1672 "digerendæ" struck through beside "dirigendæ", and its card; no console error.

