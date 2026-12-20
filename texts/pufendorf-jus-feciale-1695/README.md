# Pufendorf, *Jus feciale divinum* (Lübeck 1695)

Page transcription of the first edition, made for the edition `pufendorf-jus-feciale-1695`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `JFD95.json` | 388 (5–392) | Getty Research Institute, archive.org samuelislibbarde00pufe | title, motto, the heirs' address to the reader, Epitome, §§ 1–94 |

Scan numbers are the pages of the item's PDF (396 pages; the scandata's leaf 0, a colour card, is not in the PDF). Scans: 5 title (Lubecæ 1695); 6 the motto, Zach. VIII. 19; 7–8 "Lectori pio et candido salutem" (italic, unnumbered); 9–13 the Epitome (pp. 5–9); 13–392 the text (pp. 9–388). Printed page = scan − 4 from scan 10. Scans 1–4 and 393–396: covers and blank leaves.

## Method

- The copy: a clean scan with show-through of the other side of the leaf on many pages. The PDF is rendered by `tools/transcription/render2.py`.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_JFD95.md`, in a pilot (scans 5–16) and 19 batches of about 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, the -que sign as "q;", tildes as printed, side notes with the body line they stand beside; the compositor's hooked line filler is left out. Markers: `<<LECTORI>>`, `<<EPITOME>>`, `<<TEXTUS>>`, `<<§ n>>`.
- Fixed by hand after the first readers: § 13 quotes a union formula in its own §§ I–XXIV (scans 55–86). The readers marked these as `<<§ n>>`; they are now `<<FORM n>>` (FORM 1 added on scan 55). The marker of § 37, printed "§. 137." (scan 142), is `<<§ 37>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_JFD95.md`): Claude Opus read every page again against the image, in 20 batches of 20 scans. 1,844 corrections: punctuation 1,308 (most of them a space before a comma), italics 193, long s 139, words 96, other 30, side notes 26, accents 23, line-end hyphens 19, Greek 7, tildes 3. Applied by `tools/transcription/apply_check_car24.py --vol JFD95`.
- Fixed by hand after the second reading: two words run together ("inScripturis", scan 308; "quiaDeus", 340).
- The readers differ on the space the print sets before ";", ":" and "?": some kept it, some dropped it. The edition's reading text drops it, and the space before a comma.
- Checks (`tools/transcription/qc_jfd95.py`): every scan has a file; printed pages in sequence; the markers; §§ 2–94 in order; formula §§ I–XXIV in order; catchwords against the next page's first word; side notes; marks of doubt. Shingles against archive.org's OCR of the copy (`tools/transcription/qc_shingle.py JFD95`): median 0.71; the lowest pages (170, 174, 175, 178, 202–204) are blurred in the OCR or set as lists of Bible references.
- 13 marks of doubt remain, under blots or damaged type: [?] for a letter, [...] for lost letters, [word?] for a reading from the sense (scans 13, 29, 34, 111, 190, 194, 212, 230, 257, 267, 269, 293). A check copy for these places: the Lübeck 1716 reprint, archive.org bub_gb_oEjl94uGosgC.

## The print

- § 1 has no number; the Epitome numbers it.
- § 37 is printed "§. 137." (p. 138). The page numbers 316 and 374 are printed "216" and "364" (scans 320, 378).
- § 13 copies a manuscript formula, *Methodus reducendae unionis ecclesiasticae inter Romanenses et Protestantes*, dated 30 March 1683 and signed "G. A. L. H. B. E. A. H.", in §§ I–XXIV, italic, with Pufendorf's notes in roman after each. Pufendorf's comment on the whole and Joachim Hildebrand's opinion follow (scans 86–88), before § 14.
- Misprints kept: "vipetur" (scan 128), "iddictum", "rrferendum", "miſcreor" (310), "Ectnim" (316), "eonatu" (193), "alis" for "aliis" (174), "p. g." for "v. g." (79), and others the readers noted in `notes_scan`.
