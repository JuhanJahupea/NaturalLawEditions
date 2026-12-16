# Grotius, *De iure belli ac pacis libri tres* (Amsterdam: Johannes Blaeu, 1646)

Page transcription of the "Editio nova cum Annotatis Auctoris, ex postrema ejus ante obitum cura", made for the edition `grotius-de-jure-belli-1646`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `JBP46.json` | 673 (9–681) | Biblioteca Nazionale di Napoli, Google scan, archive.org bub_gb_9GTcjhD3wRgC | title, dedication to Louis XIII, Prolegomena with their annotations, Liber I–III with the annotations of each chapter, pp. 1–610 |

Scan numbers are the pages of the archive.org PDF. Scans: 9 title; 11–14 dedication; 15–26 Prolegomena; 27–32 "Annotata ad Prolegomena"; 33–681 the text, pp. 1–610. Left out: 682 onward (a passage from Joinville, the notes on the Epistle to Philemon, the indexes).

The scan holds 39 leaves twice: 146–147 repeat 144–145; 402–409 repeat 392–399 and 410 repeats 401; 469–478 repeat 459–468; 519–526 repeat 509–516 and 527 repeats 518; 544–551 repeat 534–541 and 552 repeats 543. These scans have `repeat_of` and are not used. Scans 509–546 are bound out of order: 509–517 are pp. 456–464, 518 is p. 473, 528–534 pp. 474–480, 535–536 pp. 465–466, 537–542 pp. 467–472, 543 p. 481; 553 goes on with p. 482. The edition takes the pages of the text in the order of their printed numbers. Every page of the text is in the Naples scan; the second copy (Michigan, archive.org hvgonisgrotiide00grotgoog) was not needed.

## Method

- Claude Sonnet subagents (34, about 20 pages each) read each page image by the rules in `tools/transcription/TRANSCRIBE_PROMPT_JBP46.md`: diplomatic, long s as ſ, "q;" for the -que sign, the tilde for m and n and ꝰ for -us as printed, line breaks and line-end hyphens kept, italics marked, Greek and Hebrew in their scripts, markers `<<DEDICATIO>>`, `<<PROLEGOMENA>>`, `<<P>>`, `<<LIBER n>>`, `<<CAPUT n>>`, `<<SUMMARIUM>>`, `<<§ n>>`, `<<ANNOTATA>>`, `<<NOTA>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_JBP46.md`): Claude Opus read 385 pages (about 177,000 words) again, against full-resolution upper and lower halves of each page (`tools/transcription/halves.py`). The pages: every page of annotations, every page with 150 Greek letters or more or with three marks of doubt or more, and 16 pages where a first reader reported a slip. 5,164 corrections: Greek 2,291, punctuation 1,048, words 714, italics 336, line-end hyphens 90, long s 81, accents 78, markers 68, other 458 (numerals in small capitals, split margin notes, catchwords). Applied by `tools/transcription/apply_check_jbp46.py`.
- Paragraph starts: Claude Sonnet marked the 4 paragraph starts of the dedication and the Prolegomena in the images (`PARA_PROMPT_JBP46.md`).
- `tools/transcription/fix_jbp46.py`, after the second reading. Rules: the space the readers kept before a comma taken out, as the rules ask (6,472); `<i>` taken off Greek, which the print sets upright (538 spans); numerals in small capitals written in lower case set in capitals (98); "sſ" for "ſſ" (6); italic f read as ſ on pages without a second reading (2); a catchword written as the last line of the text taken out (20); § numbers the readers did not mark (7); 16 pages of annotations filed as text. Then 18 single corrections, each with its reason: the § markers of III.23 (see below), p. 240, the reversed C of "cIↄ Iↄ", a stray dot, four first words read from the catchword before them, three italics left open (scans 27, 115, 217) and a rough breathing typed as a quotation mark (scan 210, twice).
- Marks of doubt left in the text: 324 on 192 pages (listed in `editions/grotius-de-jure-belli-1646/provenance/open.json`), nearly all in Greek or Hebrew of the annotations ("[?]", "[...]", "[word?]", "[Hebrew]").
- Checks (`tools/transcription/qc_jbp46.py`): every scan has a file; printed pages 1–610 once each; each Liber and Caput once; in each chapter the §§ in order, against the § count of the same chapter in Barbeyrac's French (GRO24); catchwords against the next page's first word (11 differences, see below); lemmas of the annotations each after a `<<NOTA>>`. Agreement with the scan's OCR (`tools/transcription/qc_shingle.py`): median 0.69; the lowest pages are repeats, two-column chapter summaries and pages of Greek.

## The print

- Page numbers: p. 286 prints "236" (scan 320), p. 367 "467" (scan 401), p. 422 "412" (scan 465), p. 222 "212" (scan 256). The files keep the printed number except on scan 256, where the reader wrote 222; the edition uses the true numbers. On p. 240 (scan 274) the last digit is not inked.
- § numerals: I.3 § 17 prints "VIII." (p. 62); II.5 § 23 prints "XXIIII." beside § 24 "XXIV." (p. 157). The markers give the § the numeral stands for.
- II.13: the summary lists § IV, "Iuramentum dolo elicitum quando obliget"; the text prints no numeral and runs it into § III (p. 243, "Ex his quæ diximus intelligi poteſt"). The edition begins § IV there.
- III.23: the text numbers §§ VI–XI as VII–XII (p. 605), against the summary, and § XII of the summary ("Quomodo ſumenda voces vita, veſtium, adventus auxiliorum") has no numeral: it begins inside the text's "XII." at "Vitam pactus non". The edition follows the summary. The annotations cite the text's numerals.
- I.2 has 9 §§ in the text and the summary. Barbeyrac's French and the English of 1738 have 10: their § X is the end of § IX. II.15 has 17 §§, as in the English; Barbeyrac has 18.
- The Prolegomena have no numbers. The edition divides them by the 62 §§ of the English of 1738; Claude Sonnet placed each § in the Latin (the table `PROL` in `tools/transcription/jbp46_data.py`). Barbeyrac's French has 63.
- The running head of p. 332 reads "DE IVRE BELL".
- Catchwords that differ from the next page (11): p. 73 "Herodes]" over "Hercules]"; p. 109 "Rectè" over "Recte"; p. 142 "runt," over "ſunt,"; p. 233 "poſſint" over "poſſunt"; p. 438 "num-" over "nnmquid"; p. 505 "Nicolae" over "Nicolaq;"; p. 593 "inducia-" over "induciæque"; four in Greek, by an accent or a letter (pp. 93, 268, 384, 407).
