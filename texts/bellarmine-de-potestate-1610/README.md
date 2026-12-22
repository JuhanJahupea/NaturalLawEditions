# Bellarmine, *Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium* (Rome 1610)

Page transcription of the first edition (Rome: ex typographia Bartholomaei Zannetti, 1610), made for the edition `bellarmine-de-potestate-1610`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `POT10.json` | 282 (3–284) | Rome, Biblioteca Nazionale Centrale, Google scan, archive.org bub_gb_SAPwFvAuMVMC | title; imprimaturs; half-title and preface; the testimonies of writers by nation and of the councils; chapters I–XLII; the epilogue; the index of chapters; the errata |

Scans: 3 title; 4 the imprimaturs; 5–281 the text (pp. 3–277); 282–284 the index of chapters and the errata. Printed page = scan − 2 to scan 183 (p. 181), − 4 from scan 186. Scans 184–185 repeat pp. 180–181 (the copy was scanned twice there); they are transcribed and marked "other", and the edition leaves them out.

## Method

- Images: the page images (`tools/transcription/fetch_pages.py bub_gb_SAPwFvAuMVMC POT10 3 284`).
- First reading: Claude Sonnet subagents by `tools/transcription/TRANSCRIBE_PROMPT_BEL.md`, a pilot, then batches. Diplomatic, as for `LAI20.json`. Markers: `<<TITULUS>>`, `<<IMPRIMATUR>>`, `<<HALFTITLE>>`, `<<PRAEFATIO>>`, `<<SENT>>` (a heading of the testimonies), `<<CAP n>>`, `<<H>>` (another heading), `<<P>>`, `<<FINIS>>`, `<<INDEX>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_BEL.md`): Claude Opus read the 280 pages of text again against the images, in 20 batches. 680 corrections: punctuation 353, long s 91, word 76, hyphens 39, abbreviation 35, line 27, accents 20, markers 17, italics 14, other 8. Applied by `tools/transcription/apply_check_praedae.py --vol POT10`; spacing made regular by `tools/transcription/normalize_bel.py`.
- Fixed by hand: misprints the first reader had silently corrected, restored so that the errata apply ("lineat", scan 165; "ſex", scan 172); signatures L read as I (scans 163, 165, 167, 169); "cipiat" (scan 243); a catchword (scan 197).
- Checks (`tools/transcription/qc_bel.py POT10`): every scan has a file; page numbers in sequence (breaks only at the repeated scans and the two misprints); the testimonies and chapters I–XLII in order; catchwords against the next page's first word (four differ, all slips of the print: "Rex" for "Christo" on p. 63, "no" for "mano" on p. 92, "cius" for "eius" on p. 96, "tem-" for "semper" on p. 223). Shingles against archive.org's OCR (`tools/transcription/qc_shingle.py POT10`): median 0.62.
- 11 marks of doubt remain in the text: "[?]" or a word followed by "?" in brackets for a reading from the sense, "[...]" for lost letters.

## The print

- p. 184 is printed "182" (scan 188); p. 262 is printed "261" (scan 266).
- Barclay's words are set between a ¶ and a "]", then answered.
- The errata (scan 284) list 16 corrections. The edition applies all of them (`tools/transcription/bel_data.py`, ERRATA).
