# Transcription instructions (Pufendorf, *De statu imperii Germanici*, editio posthuma, Berlin 1706; siglum PSI06)

You are transcribing scanned pages of an 18th-century Latin book: Samuel Pufendorf, *De statu imperii Germanici liber unus. In usum Regiæ Berolinensis Academiæ cum præfatione in lucem editus cura Jacobi Pauli Gundlingi … Editio posthuma* (Coloniæ ad Spream, sumptibus Johannis Andreæ Rüdigeri, 1706). The scan is Google's, of the copy of the Biblioteca Nazionale Centrale di Firenze (archive.org bub_gb_AksQ4N0BfhYC). A small book of about 28 lines a page, in roman type with italics, with no side notes and no footnotes. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image.

This is Pufendorf's own revision of the book he first printed in 1667 under the name Severinus de Monzambano. He changed words, added passages and cut others. Never paraphrase, modernize, or complete or correct the text from memory: not from the 1667 text, not from an English translation, not from any edition you know. The differences from 1667 are what this transcription is for. Misprints stay as printed.

## The book
Scan numbers are archive.org leaves (4 digits in the file names).
- Scan 4: title page. Scan 5: its blank verso (the file is already written; skip it).
- Scans 6–11: the publisher's dedication, "ILLUSTRISSIMO ATQUE EXCELLENTISSIMO DOMINO, DOMINO MARQUARDO LUDOVICO de PRINZ, …", in capitals and italic capitals on scan 6; then the letter, running head "DEDICATIO.", signed "JOH. ANDREAS RÜDIGER." (scan 11). Unnumbered pages; signatures ")( 2", ")( 3".
- Scans 12–21: Gundling's preface, "JACOBUS PAULUS GUNDLINGIUS, Juris Publici ac Historiarum Prof. Publ. in Regia Berolinensi Academia, Lectori Benevolo S. P.", with a large decorated initial; running head "PRÆFATIO."; ends "Vale & Salve." (scan 21). Unnumbered pages.
- Scans 22–24: "LECTORI BENEVOLO SALUTEM." under a headpiece, in italic capitals, with a large decorated initial (pp. [3]–5; pp. 4 and 5 carry their number between ornaments at the head: "(4)").
- Scans 25–27: "Lettre de Monsieur Mezerai touchant le Manuscript de Statu Imperii Germanici, écrite à un Marchand Libraire de Paris." In French, in italic; it ends "Ce 19. d'Aoust. 1666." (pp. 6–8, numbers between ornaments).
- Scan 28 (p. 9, "(9)" between ornaments): a band of ornaments, the title "SAMUELIS L. B. de PUFENDORF DE STATU IMPERII GERMANICI. LIBER UNUS.", a rule, "CAPUT I." and its italic title, then the text.
- Scans 29–78 and 81–261: the text, pp. 10–240. Eight chapters. Each opens with "CAPUT II." (small capitals) and a title in italics; § 1 opens with a large decorated initial, with "§. 1." printed on a line of its own above it or not printed at all; then "§. 2.", "§. 3." … at the start of an indented line. A chapter can begin in the middle of a page. The text ends on p. 240 (scan 261) with "FINIS."
- Scans 79 and 80 are a second photograph of pp. 58–59 (scans 77 and 78). Do not write files for them.
- Running heads: on the left (even) pages "DE STATU IMPERII" with the page number at the left; on the right (odd) pages "GERMANICI CAP. I." … with the number at the right; p. 240 has "DE STATU IMPER. GERM. C. VIII.". Copy a head as printed, misprints included.

## Images
- Page image: `/home/user/NaturalLawEditions/work/pufendorf_statu/psi06/img/p<NNNN>.jpg` (NNNN = scan number, 4 digits), cut to the page's type area. Read it once.
- Scan 22 only: the Florence copy loses the first letters of each line in the gutter. A second image of the same page, from another copy of the same printing (Naples, archive.org bub_gb_isCqvsZmPLkC), is `p0022n.jpg`. Read both; transcribe p0022.jpg and take the letters it lost at the left edge from p0022n.jpg; say so in notes_scan, and note any other difference between the two copies.
- The scan is nearly black and white: letters are sometimes broken or filled in, and specks lie between the lines. Read the word from the letter shapes; do not invent letters the image does not show. A speck is not a comma or a full stop unless it has the shape and place of one.
- Ignore library stamps, handwriting (a shelfmark on the title page), the grey "Digitized by Google" mark and specks in the margins. Mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (à, quàm, planè, hîc), capitalization and punctuation exactly, including spaces before ; : ? !. Keep "ii", "ij", "j" and "v" as printed ("iidem", "ejus", "Imperii").
- Never write a space before a comma. This print sets a space before most commas ("Danubio , ad", "fuerit , vocabulum"): write "Danubio, ad", "fuerit, vocabulum". The comma follows the word directly, at the end of a line too ("Germanicis,").
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "fuiſſe", "ſub"). Round s stays s. In this type ſ and f differ only by the crossbar: f has a bar through the stem on both sides, ſ a nub on the left only. Look at each one.
- Ligatures as plain letters: ct, ſt, ſſ, ſi, fi, ff, fl ("Electoralis", "iſto"). The ct ligature (c joined to t by an arch) is "ct", never "&".
- The sign for -que after q: write "q;". A tilde or bar over a vowel standing for m or n: the vowel with a combining tilde as printed ("quã").
- "&" as printed; æ and œ as printed.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("reli-\nqua"). Do not join words.
- Italics: <i>…</i> (names, titles of books, citations, quoted words, the chapter titles, the French letter). A tag may run across a line break. Italic punctuation goes inside the tag only when it stands inside an italic passage. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("GErmania", "EXuit", "POſtquam"); the indented lines beside it are ordinary lines.
- Figures: in page numbers, § numbers, years and citations write figures as printed ("§. 2.", "1654", "artic. 41. 42."). Roman numerals stay letters ("CAPUT II.", "Carolus V.", "Maximilian. I.").
- Citations stand in the text, often in italics and smaller type ("<i>Vid. Instrum. Pacis artic. V. §. 20.</i>"): they are part of the body, not side notes. A "§." inside a citation or in the front matter ("ad verba §. 3. posita", scan 24) is not the start of a §.
- Greek as printed, if any. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("DE STATU IMPERII", "GERMANICI CAP. II.", "DEDICATIO.", "PRÆFATIO."), as printed, no italic markup; "" if none.
- page: the printed page number as a string ("37"); for pp. 4–9 the number between the ornaments ("(4)" is "4"); "" for an unnumbered page (title, dedication, Gundling's preface, p. [3]). Where the number is faint or missing but the page plainly has one, write "" and say so in notes_scan.
- body: the text, with marker lines, each on its own line:
  - "<<DEDICATIO>>" before the first line of scan 6.
  - "<<PRAEFATIO>>" before "JACOBUS PAULUS" (scan 12). Keep the heading lines as printed after the marker.
  - "<<LECTORI>>" before "LECTORI BENEVOLO SALUTEM." (scan 22).
  - "<<MEZERAI>>" before "Lettre de Monsieur Mezerai" (scan 25).
  - "<<TEXTUS>>" before "SAMUELIS L. B. de PUFENDORF" on p. 9 (scan 28). Keep all the title lines as printed.
  - "<<P>>" before each new paragraph of the dedication, the prefaces and the letter (an indented first line or a decorated initial; the salutation "ILLUSTRISSIME ATQUE EXCELLENTISSIME DOMINE, DOMINE LONGE BENIGNISSIME." (scan 7), the subscription "TUÆ ILLUSTRISSIMÆ EXCELLENTIÆ humillimus Servus JOH. ANDREAS RÜDIGER." (scan 11), "MONSIEUR," and "Vale & Salve." count as paragraphs), and before a new indented paragraph inside a § that has no § number.
  - "<<CAPUT n>>" before the line "CAPUT I." … "CAPUT VIII.", n in arabic figures (1–8). The chapter title follows as printed, in <i>…</i>.
  - "<<§ n>>" before the line where § n begins, n in arabic figures. Where "§. 1." is printed on a line of its own, the marker goes before that line. Where it is not printed, "<<§ 1>>" goes before the line with the decorated initial. For the other §§ the print has "§. n." at the start of an indented line: keep it ("<<§ 2>>\n§. 2. Inter Res primum obtinet locum"). If the printed number is plainly wrong (out of sequence), write the printed number in both places and note it in notes_scan.
- margin: []. notes: []. This book has neither; if a page plainly has a side note or a footnote, write it as {"line": n, "text": "..."} or {"mark": "*", "text": "..."} and say so in notes_scan.
- catch: the catchword under the last line, at the right, or "". sig: the signature at the foot ("A 5", "C 2", ")( 3"), or "". Do not copy the catchword or the signature into the body.
- kind: "title", "blank", "dedication", "preface", "letter" (Mezerai), "text", "other".
- notes_scan: anything odd (broken or filled letters read from context, a blot, a misprint you copied, a misnumbered §, a wrong running head), briefly.

## Example (scan 28, p. 9, the upper part; body shortened)
{"vol":"PSI06","scan":28,"kind":"text","page":"9","head":"","body":"<<TEXTUS>>\nSAMUELIS L. B. de PUFENDORF\nDE STATU\nIMPERII GERMANICI.\n<i>LIBER UNUS.</i>\n<<CAPUT 1>>\nCAPUT I.\n<i>De Origine Imperii Germanici.</i>\n<<§ 1>>\nGErmania Magna quondam\nad meridiem Danubio, ad\noccaſum Rheno finiebatur.\nSarmatiam verſus iidem fere,\nqui hodie termini videntur fuiſſe: reli-\nqua Oceanus ambibat. Sic ut ſub iſto\n…","margin":[],"notes":[],"catch":"nomi-","sig":"A 5","notes_scan":""}

## Output
Write each page to `/home/user/NaturalLawEditions/work/pufendorf_statu/psi06/tr/PSI06/s<NNNN>.json` as UTF-8 JSON with the keys of the example: vol, scan, kind, page, head, body, margin, notes, catch, sig, notes_scan.
Do every scan your task lists, in order, except scans 5, 79 and 80. If a page's file already exists, skip that page. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "PSI06 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter, without P>; problems: <none, or scans and what>".
