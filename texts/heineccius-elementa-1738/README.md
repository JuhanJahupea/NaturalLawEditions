# Heineccius, *Elementa iuris naturae et gentium* (Halle: Orphanotropheum, 1738)

Page transcription of the first edition, made for the edition `heineccius-elementa-1738`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `HEI38.json` | 608 (5–612) | Getty Research Institute, Internet Archive scan, archive.org gottlheineccii00hein | title, dedication to Prince Frederick of Denmark, preface "CANDIDO LECTORI", table of chapters, Liber I–II, pp. 1–576 |
| `HEI38N.json` | 2 (224–225) | Biblioteca Nazionale di Napoli, Google scan, archive.org bub_gb_QeiUgZDCT_4C | pp. 190–191, missing from the Getty copy |

Scan numbers are the pages of the archive.org PDF. Getty scans: 5 title; 7 and 9–16 dedication; 17–32 preface (pp. I–XVI); 33–36 table of chapters (transcribed, not in the edition); 37–612 the text, pp. 1–576. Liber II begins on scan 382 (p. 346). Left out: 613 onward (the index). Pp. 190–191 are missing from the Getty copy between scans 225 and 226; they come from the Naples copy. Scans 234–235 repeat 232–233: they have `repeat_of` and are not used.

## Method

- Claude Sonnet subagents (38, about 16 pages each) read each page image by the rules in `tools/transcription/TRANSCRIBE_PROMPT_HEI38.md` (the two Naples pages: `TRANSCRIBE_PROMPT_HEI38N.md`): diplomatic, long s as ſ, line breaks and line-end hyphens kept, italics and small capitals marked, Greek and Hebrew in their scripts, the marginal summaries in `margin` with their line, markers `<<DEDICATIO>>`, `<<PRAEFATIO>>`, `<<P>>`, `<<ELENCHUS>>`, `<<LIBER n>>`, `<<CAPUT n>>`, `<<§ n>>`, `<<NOTA>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_HEI38.md`): Claude Opus read 338 pages (about 89,000 words) again, against full-resolution upper and lower halves of each page (`tools/transcription/halves.py`), in 57 batches. The pages: the front matter; every page with 20 Greek letters or more; every page with a mark of doubt; 15 pages where the § numerals broke the sequence; the pages where a first reader reported a slip; the 15 pages with the lowest agreement with the OCR; a random sixth of the rest. 1,044 corrections: punctuation 278, Greek 201, long s 178, words 132, italics 124, line-end hyphens 16, accents 5, markers 5, other 105 (catchwords set as the last line of the text, small capitals, margin notes split or misplaced). Applied by `tools/transcription/apply_check_hei38.py`.
- `tools/transcription/fix_hei38.py`, before and after the second reading. Rules: § markers whose number breaks the sequence where the printed numeral continues it (8; the readers misvalued some long additive numerals such as "LXXXXVII"); a final sigma inside a Greek word read as the στ ligature (3); "sſ" for "ſſ" (8); a Latin s for a final sigma (1); Cyrillic look-alike letters in Latin words (2); the repeated scans (2). Then 5 single corrections, each with its reason (a duplicate dedication marker, two § markers, two readings on the Naples p. 190).
- Marks of doubt left in the text: 6 on 5 pages. Scan 147 (p. 111): an ink blot covers parts of two words, "ſaeuiu[...]on" and "i[...]nt manus". Scan 37: "[?]ius". Scan 198: a Hebrew word ("[Hebrew]"). Scan 313: the book number of the *Iliad* in Greek ("[η?]"). Scan 418: "con[?]eniant".
- Checks (`tools/transcription/qc_hei38.py`): every scan has a file; printed pages 1–576 once each; each Liber and Caput once (15 and 10 chapters); the §§ of each book counted against the English of 1741 (Book I 417, Book II 231); catchwords against the next page's first word. Agreement with the scan's OCR (`tools/transcription/qc_shingle.py`, by a scan-to-leaf map, since the OCR file has 716 leaves for 644 scans): median 0.83; the lowest are scan 147 (the blot), pages of Greek and the dedication.

## The print

- § numerals. The edition numbers the §§ by place in each book; this agrees with the English of 1741. The printed numeral stays at the head of each §. 241 §§ carry a numeral other than their place:
  - Liber I: CCLXXXIII printed twice, for §§ 283 and 284 (p. 228); CCCXXXIII printed twice, for §§ 333 and 334 (p. 272); CCCLXIII skipped and CCCLXIIII printed twice, for §§ 363 and 364 (p. 299); CCCCIIII skipped, so §§ 404–417 print CCCCV–CCCCXVIII (pp. 335–345).
  - Liber II: VIII skipped, so §§ 8–123 print one more; CXXV skipped, so §§ 124–231 print two more, with two misprints inside the run: § 169 prints CLXI for CLXXI (p. 511) and § 224 prints CLXXVI for CCXXVI (p. 568); CCXXXII skipped, so §§ 230–231 print CCXXXIII–CCXXXIIII.
  - The cross-references in the text ("§. CCLXXV.") use the printed numerals.
- The preface has no paragraph indents. The edition gives it as one unit.
- Catchwords that differ from the next page: p. 136 "Ita-", p. 137 "Itque" (a misprint for "Itaque"); p. 255 "iuſti", p. 256 "pretii" (the print drops "iuſti"); p. 477 "blicae" after "reipu-", p. 478 "publicae" (the print repeats "pu"); p. 568 "ſtrictos" after "ob-", p. 569 "obſtrictos" (the print repeats "ob"). The transcription and the reading text follow the page, not the catchword.
