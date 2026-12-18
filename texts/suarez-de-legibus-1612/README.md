# Suárez, *Tractatus de legibus, ac Deo legislatore* (Coimbra: Diego Gomez de Loureyro, 1612)

Page transcription of the first edition, selections, made for the edition `suarez-de-legibus-1612`. The selections are those of Liberty Fund's *Selections from Three Works* (2015), which prints the Carnegie translation of 1944.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `LEG12.json` | 304 | Boston College (archive.org tractatusdelegib00suar) | title page; dedication; Prooemium (pp. 1–5); Book I ch. 1–7, 9, 12, 18; Book II ch. 1–20; Book III ch. 1–4, 32–33; Book VI ch. 9; Book VII ch. 1–20 |

Scan = archive.org image n, counted from 0. Printed page = scan − 13. Scans: 6 title page; 10–12 the dedication "ILLVSTRISSIMO, AC REVERENDISSIMO D. D. Alphonso Furtado à Mendoça"; 14–18 the Prooemium; 20–56, 59–68, 73–78, 91–98 Book I (chapter starts 1 20, 2 23, 3 27, 4 34, 5 37, 6 44, 7 51, 8 56, 9 60, 10 67, 11 73, 12 76, 13 78, 17 91, 18 94, 19 97); 112–207 Book II (1 113, 2 116, 3 120, 4 125, 5 128, 6 132, 7 142, 8 146, 9 148, 10 151, 11 156, 12 161, 13 163, 14 166, 15 175, 16 186, 17 193, 18 197, 19 200, 20 204); 209–226 and 345–358 Book III (1 210, 2 214, 3 216, 4 219, 5 223, 32 347, 33 350, 34 355); 677–686 Book VI (9 678, 10 686); 783–878 Book VII (1 783 to 20 872, "FINIS" on 878). A leaf at the edge of a range carries the end of the chapter before or the start of the chapter after. Not transcribed: the licences, the other chapters, the indexes.

## Method

The same for the three Suárez texts (`suarez-defensio-fidei-1613`, `suarez-de-triplici-virtute-1621`).

- Images: archive.org page images at full size (375 ppi). `tools/transcription/crop_quarters.py` cuts a two-column page into four images (each column, top and bottom half, at the emptiest row near the middle) and a one-column page into two. `tools/transcription/seams_suarez.py` makes a band image around each cut for the second reader.
- First reading: Claude Sonnet subagents read each page by `tools/transcription/TRANSCRIBE_PROMPT_SUAREZ.md`, in 41 batches of up to 10 scans (one scan, TRV21 503, read again after a batch skipped it). Diplomatic: long s as ſ, u/v and i/j as printed, the bar for m or n as a combining tilde, "q;", ę, ꝑ, ꝓ, ꝙ, ꝰ as printed, line breaks and line-end hyphens kept, italics marked, side notes with the body line they stand beside. Markers: `<<TITULUS>>`, `<<DEDICATIO>>`, `<<PRAEFATIO>>`, `<<PROOEMIUM>>`, `<<H>>`, `<<LIBER n>>`, `<<CAP n>>`, `<<DISP n>>`, `<<SECT n>>`, `<<§ n>>` (the margin's paragraph number), `<<P>>`, `<<FINIS>>`.
- Rule fixes before the second reading (`tools/transcription/fix_suarez.py`, the three texts together): 4,421 spaces before a point taken out; 30 catchwords copied as the last body line moved to the catch; 247 "ĉ"/"ć" (some readers' mark for the ct ligature) made c; 23 "sſ" and 10 "post-" with a round s made long; 25 slips the readers reported; 4 Cyrillic letters; 2 margin sub-numbers that a reader had set as paragraph markers; the direction line of TRV21 moved to "foot".
- Second reading (`tools/transcription/CHECK_PROMPT_SUAREZ.md`): Claude Opus read 77 pages again against the images: the dedications and title pages, the pages with the most words missing from the OCR, and the pages where a line was marked lost at a cut or a paragraph number broke its sequence. Here 45 pages, 319 corrections: words 86, accents 74, abbreviation signs 56, punctuation 48, italics 26, line-end hyphens 21, lost or merged lines 5, markers 2, other 1; side notes replaced on 25 pages. Applied by `tools/transcription/apply_check_praedae.py --vol LEG12`. The four lines marked lost at a cut (scans 34, 123, 217, 789) were not lost: the band images show the lines on each side of the cut follow on.
- Rule fixes after the second reading (`fix_suarez.py --after`, the three texts together): 1,899 spaces set after a comma, semicolon or colon and 308 after a full stop before a capital; ſſ before i made ſs in the two Coimbra prints (410), which set "poſsit", "neceſsitas" (the base OCR reads "pofsi" 1,186 times and "poffi" 10 times); 14 "ç" typed for ę or c.
- Check: `tools/transcription/qc_suarez.py`. Words of five letters or more that the base's OCR (the same leaf or its neighbours) and the Lyon 1613 reprint's OCR (archive.org tractatusdelegib00suar_1) both lack, with ae/e, u/v, i/j and the tilde for m or n allowed for: 1,157 of 78,020 (1.5%), most of them abbreviated forms and the OCR's misreadings. Marks of doubt left: 6, on scans 36, 156, 160, 161, 222 and 681.

## The print

- Page numbers misprinted: 779 as "77" (scan 792), 786 as "86" (799), 806 as "804" (819).
- Paragraph numbers out of sequence, kept as printed: 24 printed "34" (43); 8 and 10 twice (62–64); 7 twice and no 6 (92, 177); no 6 (130); 4–5 after 13 (138); no 10 (140); no 4 (791); 4–5 after 11 (816); no 13 (819); "51" for 15 (820); 10 printed "01" (797); 25 twice (861–862). The number often stands beside the second line of its paragraph; the marker is set at the paragraph's first line.
- The fount's q in -que carries a stroke ("atq́ue", "neq́ue"); the second readers wrote it q́, the first readers mostly plain q: 156 "q́ue" against 477 "que".
- The print often breaks a word at a line end without a hyphen. The second readers removed the hyphens that the first readers had added; on the other pages some added hyphens stand.
- Misprints are kept ("uaturalem", "Homcid.", "ttactaui"); the second readers' remarks list them.
