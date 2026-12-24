# Pufendorf, *De statu imperii Germanici* (editio posthuma, Berlin 1706)

Page transcription of the editio posthuma, made for the variants layer `changes-1706` of the edition `pufendorf-de-statu-imperii-1667`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `PSI06.json` | 256 (4–78, 81–261) | Biblioteca Nazionale Centrale di Firenze, Google digitization, archive.org [bub_gb_AksQ4N0BfhYC](https://archive.org/details/bub_gb_AksQ4N0BfhYC), public domain mark | title, Rüdiger's dedication, Gundling's preface, the preface "Lectori benevolo salutem", Mézeray's letter, chapters I–VIII (pp. 9–240) |

*Samuelis L. B. de Pufendorf De statu imperii Germanici liber unus. In usum Regiæ Berolinensis Academiæ cum præfatione in lucem editus cura Jacobi Pauli Gundlingi … Editio posthuma.* Coloniæ ad Spream, sumptibus Johannis Andreæ Rüdigeri, 1706.

Scan numbers are the leaf numbers of the archive.org item (0-based, 265 leaves; image `https://archive.org/download/bub_gb_AksQ4N0BfhYC/page/n<scan>.jpg`). Scans: 4 title (p. [1]); 5 its blank verso; 6–11 the dedication to Marquard Ludwig von Prinz, signed Joh. Andreas Rüdiger (unnumbered); 12–21 Gundling's preface (unnumbered); 22–24 the preface "Lectori benevolo salutem", unsigned, pp. [3]–5; 25–27 Mézeray's letter to a Paris bookseller, 19 August 1666, in French, pp. 6–8; 28–78 the text, pp. 9–59 (page = scan − 19); 79–80 a second photograph of pp. 58–59, not transcribed; 81–261 the text, pp. 60–240 (page = scan − 21), ending "FINIS.". Not transcribed: binding and endleaves (0–3, 262–264).

## Method

- `tools/transcription/psi06_crop.py` cuts each leaf to its type area (`work/pufendorf_statu/psi06/img/`). On scan 22 the Florence copy loses the first letters of each line in the gutter; the readers had the same page of the Naples copy (archive.org bub_gb_isCqvsZmPLkC, leaf 22) and supplied the letters from it. The OCR of the two copies, compared line by line, shows such a loss on no other page.
- Claude Sonnet read each page image by `tools/transcription/TRANSCRIBE_PROMPT_PSI06.md`, in a pilot (scans 22–33) and 21 more batches (`work/pufendorf_statu/psi06/batches.json`). Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, misprints copied. Markers: `<<DEDICATIO>>`, `<<PRAEFATIO>>`, `<<LECTORI>>`, `<<MEZERAI>>`, `<<TEXTUS>>`, `<<CAPUT n>>`, `<<§ n>>`, `<<P>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_PSI06.md`): Claude Opus read every page again against the image. It listed 73 changes, all applied by `tools/transcription/psi06_apply_check.py`: punctuation 53, long s 13, italics 4, accent 1, word 1, other 1. The first reading is kept in `work/pufendorf_statu/psi06/tr/PSI06_first/`.
- Checks (`tools/transcription/psi06_qc.py`): every scan has a file; printed pages in sequence; the markers; the §§ of each chapter in order (I 15, II 15, III 10, IV 9, V 28, VI 9, VII 10, VIII 4); catchwords against the next page's first word; the share of each page's 8-letter sequences in the archive.org OCR of both copies (median 0.87; lowest on Mézeray's French and the title).
- One mark of doubt was left by the readers: p. 30 (scan 49), the first letters of "tanquam" are lost in the Florence copy. The Naples copy prints "tanquam". The data step (`tools/transcription/psi06_data.py`, SETTLE) reads "tanquam" there, and "Romanorum" on p. 92 (scan 113), where the n is broken at the top in both copies. The file keeps the readings as the readers gave them.
- `tools/transcription/psi06_export.py` writes `PSI06.json`.

## The print

- Chapter VIII has §§ 1–4 against 1667's 1–10. § 1 and § 4 are rewritten; 1667 VIII.5–10 are not in 1706. The preface "Lectori benevolo salutem" says the matter on religion at the end of the book was left out.
- § 1 has no printed number in chapters I (p. 9), II (p. 41), III (p. 74) and V (p. 115).
- Misprints, kept: p. 8 "imptimer" (Mézeray's letter); p. 38 "inaugutatio"; p. 66 "Prote-/testantium"; p. 92 "Romauorum" as the readers saw it (a broken n, read "Romanorum" in the edition); p. 105 "elctione"; p. 109 "dejicienddum"; p. 146 "ob-/obtinuerit"; p. 171 "superioriras"; p. 185 "absutæ"; p. 201 "Camiolæ" (both copies print m; 1667 "Carniolæ"); p. 206 "aliisi nstructos"; p. 227 "benficia"; p. 239 "videndnm"; p. 240 "irrumbere". Doubled syllables at line ends: scan 19 "freme-/mebant", p. 50 "Baro-/rones", p. 234 "exce-/cedentes".
- p. 227 ends "usurpa-" with the catchword "pari", and p. 228 opens "pari".
- Catchwords that differ from the next page: scan 16 "Cor" (scan 17 opens "Consiliarius"). Scans 6 and 21 have no catchword.
- Doubtful marks read on the images: scan 25 "MONSIEUR," a comma (a speck stands above it); p. 137 "facultas", whose f is broken at the top.
