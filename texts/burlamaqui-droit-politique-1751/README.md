# Burlamaqui, *Principes du droit politique* (Amsterdam: Zacharie Chatelain, 1751, 2 vols)

Page transcription of the two volumes, made for the edition `burlamaqui-droit-politique-1751`.

| File | Canvases | Copy | Contents |
|---|---|---|---|
| `PDP51T1.json` | 304 (title, 7–309) | MDZ, Bayerische Staatsbibliothek, bsb10040032 | Tome I: Parties I–III, pp. 1–303 |
| `PDP51T2.json` | 221 (title, 3–222) | MDZ, bsb10040033 | Tome II: Partie IV, pp. 1–220 |

Scan numbers are the MDZ canvases. Printed page = canvas − 6 (tome I), canvas − 2 (tome II). The tables of chapters (tome I canvases 3–6, tome II 223–226) are not transcribed.

## Method

- Claude Sonnet subagents, about 24 pages each, read each page image (1300 px wide, from MDZ's IIIF service) by the rules in `tools/transcription/TRANSCRIBE_PROMPT_PDP51.md`: diplomatic, long s as ſ, line breaks and line-end hyphens kept, italics marked, markers `<<PART n>>`, `<<CHAP n>>`, `<<§ n>>` where the print opens a Part, a chapter or a numbered paragraph ("§. XIV.").
- Checks (`tools/transcription/qc_pdp.py`): every canvas has a file; printed page numbers; each Part and chapter once; in each chapter the §§ run 1..n once and in order, and their number equals the number of §§ in the chapter of the English (Liberty Fund, 2006); catchwords lead into the next page; agreement with MDZ's own OCR of the canvas (words of six letters or more found in the OCR: median 1.00, lowest page 0.85).

## The print

- Part II has no chapter VII: chapter VI is followed by "CHAPITRE VIII" (the table of tome I calls it VII; Nugent's English also prints VIII).
- Part IV, chapter VIII, numbers its section "De la Neutralité" from § I again (the edition's P4.8bis).
- Tome I p. 107 (canvas 113): the note marked "(5)" is called "(2)" in Partie II ch. I § 31. The edition keeps the printed marks and attaches the note to § 31.
- Part III, chapter V, prints "§. VIII." twice and no "§. VII.": the first is marked as § 7.
- Some §§ lack the sign "§" ("XVII.", "XXX."): marked as printed numbers.
