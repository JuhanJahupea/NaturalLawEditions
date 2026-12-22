# Bellarmine, *De laicis sive saecularibus* (Paris 1620)

Page transcription of the third book of the second general controversy of Bellarmine's *Disputationes de controversiis christianae fidei*, tom. II (Paris: Pierre Billaine, 1620), made for the edition `bellarmine-de-laicis-1620`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `LAI20.json` | 26 (270–295) | Rome, Biblioteca Nazionale Centrale, Google scan, archive.org bub_gb_ro9lq_bPMkEC | the book heading; chapters I–XXII; the colophon of the controversy |

Each scan is one page of two columns: scan 270 = coll. 505–506, scan 295 = coll. 555–556. Column 528 is printed "518" (scan 281).

## Method

- Images: the full-size page images (2500 × 4180), each cut into four (left and right column, upper and lower half) by `tools/transcription/crop_quarters.py`.
- First reading: Claude Sonnet subagents by `tools/transcription/TRANSCRIBE_PROMPT_BEL.md`, a pilot, then batches. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, abbreviation signs and accents as printed, catchwords and signatures in their own fields. Markers: `<<LIBER>>`, `<<CAP n>>`, `<<P>>`, `<<FINIS>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_BEL.md`): Claude Opus read every page again against the four images, in 7 batches. 452 corrections: punctuation 187, edge 87, word 64, abbreviation 33, other 29, long s 17, italics 16, hyphens 9, markers 6, accents 3, line 1. Applied by `tools/transcription/apply_check_praedae.py --vol LAI20`; spacing made regular by `tools/transcription/normalize_bel.py`.
- Edge letters: on some pages the scan cuts off the last letters of the lines of the right column. The second reader supplied them from the first edition (Ingolstadt: Sartorius, 1588, archive.org ARes14206, *De laicis* coll. 629–700), where the letters visible in 1620 agree with it. Where 1588 does not settle a reading, "[?]" stays.
- Fixed by hand: the Hebrew of scan 271 (below); a doubled comma after ὁμοούσιον (scan 288).
- Checks (`tools/transcription/qc_bel.py LAI20`): every scan has a file; column numbers in sequence (one break, the misprinted "518"); chapters I–XXII in order; catchwords against the next page's first word (two differ, both abbreviations: "SECVNDO." for "Secundo", "Et cap. 73." for "Et c. 73."). Shingles against archive.org's OCR (`tools/transcription/qc_shingle.py LAI20`): median 0.19. The OCR of this copy is very poor; the shingle offsets were checked by hand.
- 34 marks of doubt remain in the text, all "[?]": a letter or a word read from the sense. Most stand at the cut edge.

## The print

- Column 528 is printed "518".
- The Hebrew on scan 271 (coll. 507–508) is set left to right: the letters of נשקו בר (Ps. 2:12), אדוני and יהוה (Ps. 15:2) stand in reverse order. The transcription gives them in Hebrew order.
- The text is that of Venice 1599 with the corrections Bellarmine printed in his *Recognitio librorum omnium* (Rome 1607; Ingolstadt 1608). It lacks the passages he added by hand in 1608 to his copy of 1599 (Rome, APUG 1363–1366), which the posthumous editions and Liberty Fund's English print. The English layer of the edition flags four of them.
