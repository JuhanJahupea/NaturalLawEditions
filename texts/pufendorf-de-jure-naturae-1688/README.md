# Pufendorf, *De jure naturae et gentium libri octo* (Amsterdam 1688)

Page transcription of the edition of Amsterdam 1688 ("Editio ultima, auctior multo, et emendatior", Andreas ab Hoogenhuysen), made for the edition `pufendorf-de-jure-naturae-1688`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `DJN88.json` | 938 (74–1011) | The Carnegie facsimile (Classics of International Law, Oxford 1934, vol. 1), Kansas City Public Library copy, scanned by the Digital Library of India (archive.org `in.ernet.dli.2015.88506`) | title, the prefaces of 1684 and 1672, Books I–VIII (pp. 1–928), the Index capitum (pp. 929–930) |

Scan numbers are the leaves of the archive.org item (1090 leaves; `https://archive.org/details/in.ernet.dli.2015.88506/page/n<scan>/mode/1up`). Scans: 74 the title of 1688; 75 its blank verso; 76–77 the preface of 1684 ("PRÆFATIO Alteri Editioni præmiſſa. LECTORI BENEVOLO S."); 78–81 the preface of 1672 ("LECTORI BENEVOLO S. P."); 82–1009 the text, pp. 1–928 (page = scan − 81); 1010–1011 the Index capitum, pp. 929–930. Not transcribed: the Carnegie matter (leaves 0–73 and 1018–1089: Scott's preface, Simons's introduction, the errata and the appendix of Greek quotations) and the Index rerum (pp. 930–936, from line 32 of scan 1011 to scan 1017).

## Method

- `tools/transcription/djn_crop.py` cut each page from the 600-ppi PDF of the item to its type area and split it at a line gap near the middle into two images (`work/djng/img/`), with an overlap of 10 px (70 px where the page has no clear gap).
- Claude Sonnet read each page by `tools/transcription/TRANSCRIBE_PROMPT_DJN.md` in 78 batches (`work/djng/batches.json`, djn00–djn77). Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, the -que sign as "q;", tildes, accents and e caudata (ę) as printed. Markers: `<<PRAEFATIO 1684>>`, `<<PRAEFATIO 1672>>`, `<<P>>`, `<<LIBER n>>`, `<<CAPUT n>>`, `<<SUMMARIUM>>`, `<<§ n>>`, `<<INDEX>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_DJN.md`): Claude Opus read every page again against the image, in 78 batches (`work/djng/tr/DJN88_check/`). `tools/transcription/djn_apply_check.py` applied 583 changes (word 157, long s 148, punctuation 82, accent 79, Greek 53, italic 29, tilde 7, hyphen 3, marker 1, other 24). It dropped 1,887 changes that only put back or took out the space the print sets before ; : ? (the readers treated it in different ways; the reading text takes it out everywhere). 3 changes did not match the file. The first reading is kept in `work/djng/tr/DJN88_first/`.
- The italic ſs ligature (ß in some readings) is written "ſs" in the file (126 places).
- Checks (`tools/transcription/djn_qc.py`, `work/djng/qc.json`): every scan has a file; printed pages in sequence; the markers; 74 chapters (I 9, II 6, III 9, IV 13, V 13, VI 3, VII 9, VIII 12); the §§ of each chapter in order; the items of each summary; running heads; catchwords against the next page; shingles against the OCR of the same page (median 0.59), of the Rome 1706 reprint (median 0.70) and of the Lund 1672 first edition (median 0.62). No page matches a neighbouring leaf better than its own.
- 145 marks of doubt were left in the file ([?] for a letter, [...] for a lost stretch, [word?] for a reading from the sense). 103 of them, and 11 doubtful readings the second reader named, were settled on the images for the edition, with the 1672 and 1706 printings and the sources quoted as aids (`tools/transcription/djn_data.py`, SETTLE, with the reason for each).
- Slips: two further readings of the transcription looked for slips (Claude Sonnet, Claude Opus; `tools/transcription/SLIPS_PROMPT_DJN.md`). Their 2,825 proposals were settled against the OCR of the same scan, the Carnegie errata and crops of the page images read by Claude Opus (`tools/transcription/djn_slipcheck.py`, `SLIPCHECK_PROMPT_DJN.md`). 103 were transcription errors; they are corrected for the edition (`djn_data.py`, SLIPS). 2,710 proposals found the print as transcribed: those readings are kept as printed (`editions/pufendorf-de-jure-naturae-1688/provenance/kept_as_printed.json`). This file keeps the transcription as read; SETTLE and SLIPS apply in the data step.
- Doubts (2026-12-28): the 17 marks of doubt left, the readings settled with a doubt and the 14 στ ligatures were read again on full-size crops of the 1688 images beside Lund 1672 and Frankfurt 1706 (Claude Opus; `tools/transcription/djn_doubts.py`, `DOUBTS_CHECK_PROMPT_DJN.md`). Five readings change in the data step (`djn_data.py`, DOUBTS): II.5.18 "l. 6.", III.6.11 "*Is*", IV.2.2 "προστάττετε", VIII.5.1 "tranſmitterè" (the grave as printed), VIII.9.3 "προστάγματα".
- 15 marks of doubt remain in the reading text, most of them figures in citations: the 1688 print does not show the figure. The readings of 1672 and 1706 beside them are listed in `editions/pufendorf-de-jure-naturae-1688/provenance/PLAN.md`.
- Greek: the readers completed some broken Greek from the standard texts (for example the Theognis line on scan 738). Such places are marked in the readers' notes and are not all checked letter by letter.

## The print

- Unnumbered pages: p. 1 (scan 82), p. 457 (scan 538, the first page of Book V), p. 529 (scan 610, number not printed).
- Misprinted page numbers: 478 printed "458" (scan 559), 591 "561" (672), 613 "913" (694), 621 "921" (702), 776 "766" (857), 909 "809" (990).
- Misnumbered §§: IV.3 § 6 printed "§. 7." (scan 442); V.3 § 6 printed "§. 9." (565); VII.1 § 11 printed "§. 12." (739; no § 11 is printed); VIII.3 § 23 printed "§. 33." (903). VIII.5 § 6 begins inside a line (scan 955).
- Summaries: VII.1 item 2 is printed "1."; VIII.6 item 23 is printed "13."; several items cover two §§ ("17. 18.").
- Misprints kept, for example "reluctartem" (scan 84), "corrupro" (109), "alieujus" (134), "lactanti" (511, catchword "luctan-"), "do-mo" for demo (526).
- 69 running heads differ from the expected head (for example "CAPIT", wrong chapter numbers). 24 catchwords differ from the next page; scans 355, 488, 605 and 981 have none.
- The book has no marginal notes and no footnotes: citations stand in the text.
