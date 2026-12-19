# Pufendorf, *De habitu religionis christianae ad vitam civilem* (Bremen 1687)

Page transcription of the first edition, made for the edition `pufendorf-de-habitu-1687`, and the English text of Crull's translation.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HAB87.json` | 239 (5, 7–244) | Rome, Biblioteca Nazionale Centrale, Google scan, archive.org bub_gb_K5UKOICcYckC | title, dedication to Friedrich Wilhelm of Brandenburg, Epitome, §§ 1–54, the appendix on Houtuyn |
| `A56257.xml` | | EEBO-TCP A56257 (keyed 2010, CC0) | Crull's translation, *Of the Nature and Qualification of Religion, in Reference to Civil Society* (London 1698) |

Scan numbers are the pages of the item's PDF (254 pages). Scans: 5 title (Bremen, Anthonius Guntherus Schwerdfeger, 1687); 7–20 the dedication (italic, unnumbered); 21–24 the Epitome (pp. 1–4); 25–215 the text (pp. 5–195); 216–244 "APPENDICIS loco … Animadversiones ad aliqua loca … Politicæ … Adriani Houtuyn" (pp. 196–224). Printed page = scan − 20 from scan 21. Scans 246–254 repeat pp. 216–224 and are not transcribed. Not transcribed: the title verso (6) and the end leaves.

## Method

- The copy: a dark Google scan with blots, show-through and handwritten notes in the margins of some pages (scans 43–55). The PDF is rendered by `tools/transcription/render2.py`.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_HAB87.md`, in a pilot (scans 25–34) and 12 batches of about 20 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, the -que sign as "q;", tildes as printed, quotation marks at line ends kept, side notes with the body line they stand beside. Markers: `<<DEDICATIO>>`, `<<EPITOME>>`, `<<TEXTUS>>`, `<<APPENDIX>>`, `<<§ n>>`.
- Fixed by hand after the first readers: a dotless ı for i (scans 136, 240), "ilIas" for "illas" (165), the catchword copied as the last body line (202).
- Second reading (`tools/transcription/CHECK_PROMPT_HAB87.md`): Claude Opus read every page again against the image, in 20 batches of 12 scans. 903 corrections: punctuation 611 (most of them a space before a comma), words 82, long s 64, accents 55 (most of them the accent of "q́;"), side notes 13, italics 11, line-end hyphens 8, tildes 5, other 54 (most of them catchwords copied into the body). Applied by `tools/transcription/apply_check_car24.py --vol HAB87`; one change did not apply because the line already read as corrected.
- Checks (`tools/transcription/qc_hab87.py`): every scan has a file; printed pages 1–224 in sequence; the markers; §§ 1–54 in order; catchwords against the next page's first word; side notes; marks of doubt. Shingles against archive.org's OCR of the copy (`tools/transcription/qc_shingle.py HAB87`): median 0.53; the OCR is poor and did not single out bad pages.
- 30 marks of doubt remain, almost all under blots or in faint Greek: [?] for a letter, [...] for lost letters, [word?] for a reading from the sense (scans 27, 31–34, 38, 46, 56, 58, 59, 69, 70, 73, 74, 79, 80, 96, 130, 134, 137, 138, 147, 154, 155, 162, 168, 176, 203, 209). archive.org has no other copy of the 1687 print.

## The print

- No "§. 36.": the Epitome lists § 36 ("An in Ecclesia opus sit judice controversiarum?") and its side note stands on p. 112 (scan 132, beside "Enim vero si res penitius inspiciatur"), but the text runs on from § 35 to § 37 without a number. Crull's translation (1698) has no § 36 either.
- Catchwords that differ from the next page: scan 118 "§. 30." (p. 99 opens "§. 32."), 191 "quæ" ("qvæ"), 231 "quis" ("qvis").
- Misprints kept: "Dverſa" (scan 23), "Æpyptiorum" (54), "ſctipturæ" (126), "dſpone-" (223), and others the readers noted in `notes_scan`.
- The print sets both "qu" and "qv" ("qvæ", "qvod"), "ſ" and "s" in the same words, and "q́;" with and without the accent. All as printed.

## The English: `A56257.xml` and `crull_gaps.json`

- `A56257.xml`: Crull's translation (London 1698), as keyed by EEBO-TCP (CC0). It marks 271 gaps: 262 illegible spots and 9 foreign (Greek) words.
- `crull_gaps.json`: the gaps read from the print (`tools/transcription/habitu_gaps.py`). Each TCP page is matched to a page of the Google scan of the 1698 print (archive.org natureandqualif00crulgoog) by its OCR; where that copy lacks the page or repeats it, the EEBO film (archive.org bim_early-english-books-1641-1700_of-the-nature-and-qualif_pufendorf-samuel_1698). 90 of the 93 pages with gaps come from the Google scan. Claude Sonnet read the 271 gaps on full-width page images, in 19 batches of 5 pages. Keys G1 … G271 in the order of the XML; `reading` replaces the gap; `sure`; `note`.
- 61 readings are not sure: faint side notes (mostly Bible references), small Greek, damaged letters, and letters the Google copy loses in the gutter (read from the sense). G73 (a side note under an ink blot) has no reading. G57 and G182: the print has no letter there.
- Where a reading and the keyed letters next to the gap overlap, `tools/transcription/en_align_habitu.py` (FIX) sets the words as the print has them (G57, G121, G148, G219–220, G227, G255).
