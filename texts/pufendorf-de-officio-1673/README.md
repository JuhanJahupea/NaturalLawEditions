# Pufendorf, *De officio hominis et civis juxta legem naturalem libri duo* (Lund: Adam Junghans, 1673)

Page transcription of the first edition, made for the edition `pufendorf-de-officio-1673`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `OFF73.json` | 320 | Biblioteca Nazionale Centrale di Roma, Google scan, archive.org bub_gb_ogpvvNQzwfwC | title, dedication, preface, Elenchus capitum, Liber I–II, pp. 1–240 |
| `OFF73B.json` | 1 (canvas 192) | Staatsbibliothek Bamberg, MDZ bsb11706778 | p. 160, which the Rome scan lacks |

Scan numbers are the pages of the archive.org PDF (OFF73) and the MDZ canvas (OFF73B). Scans: 5 title; 7–13 dedication to Gustav Otto Stenbock; 14–33 "Lectori benevolo salutem"; 34–36 Elenchus capitum; 37–316 the text, pp. 1–240. Google scanned some sheets twice: scans 42–51, 122–133, 140–148 and 201–210 repeat earlier scans. These 41 scans have kind "repeat" and name the scan they repeat; they are not transcribed. The Elenchus is transcribed but not taken into the edition.

## Method

- Claude Sonnet subagents (14, about 20 pages each) read each page image by the rules in `tools/transcription/TRANSCRIBE_PROMPT_OFF73.md`: diplomatic, long s as ſ, "q;" for the -que sign, the tilde for m and n and the sign ꝰ for -us as printed, line breaks and line-end hyphens kept, italics marked, markers `<<DEDICATIO>>`, `<<PRAEFATIO>>`, `<<ELENCHUS>>`, `<<LIBER n>>`, `<<CAPUT n>>`, `<<§ n>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_OFF73.md`): Claude Opus read 55 pages (about 10,000 words) again against the images: the 25 pages that agree least with the scan's OCR, 6 pages the first readers flagged and 24 more at random. 148 corrections (punctuation 42, words 37, long s 26, accents 11, italics 10, line-end hyphens 5, other 17), applied by `tools/transcription/apply_check_off73.py`.
- The first readers often wrote the catchword or the signature as the last line of the text. `apply_check_off73.py` removed 143 such lines.
- `tools/transcription/fix_off73.py`: 32 more corrections, each with its reason. Three come from the catchword check. Thirteen settle the marks of doubt the readers left in the text ("[?]"), read again in the image on 2026-12-08: blots, pen strokes, faint letters, a line end the scan cuts (p. 182, "ſinguli"), the -us sign, and the Greek ligatures of "ἀμύητος" (preface). Thirteen write the sign ꝰ where the readers wrote "us" or a superscript 9.
- The Elenchus keeps three marks of doubt; it is not in the edition.
- Checks (`tools/transcription/qc_off73.py`): every scan has a file; printed pages 1–240 once each and in order; each Liber and Caput once; in each chapter the §§ in order, against the § count of the same chapter in Barbeyrac's French (DEV56); catchwords against the next page's first word (one difference, a misprint of the print: see below). Agreement with the scan's OCR (`work/tr/off73_qc.json`; words folded for the OCR's usual confusions): median 0.82, lowest page 0.63. The Google OCR of this copy is poor.

## The print

- The Rome scan lacks p. 160. It comes from the Bamberg copy, which shares the page breaks there but numbers the page 162: its pp. 160–161 carry the text of the Rome copy's pp. 158–159. The edition keeps the Rome numbers.
- Eight § numbers are misprinted. The edition counts the §§ in order and keeps the printed number in the text: I.2 § 16 printed 19 (p. 27); I.5 § 6 printed 8 (p. 51); I.9 § 6 printed 9 (p. 85); I.14 § 2 printed 1 (p. 120); I.17 § 8 printed 3 (p. 144); II.6 § 9 printed 6 (p. 182); II.14 § 16 printed 14 (p. 226); II.15 § 4 printed 2 (p. 227). Each was checked on the image or in the OCR.
- p. 186 begins "terat," under the catchword "ſerat," (the word is "exſerat").
- p. 180 prints "cautum erit- Sed" with a hyphen for the point.
- p. 42 prints "tunc fores Deus" for "fore" (I.4.5).
- I.5 has 24 §§. DEV56 and the 1716 English have 31: they add §§ from the *De jure naturae et gentium* II.iv.
- I.13 has 11 §§, as in the 1716 English. The loci of the DEV56 corpus mark only §§ 1–5 of the chapter (scans 428–434).
