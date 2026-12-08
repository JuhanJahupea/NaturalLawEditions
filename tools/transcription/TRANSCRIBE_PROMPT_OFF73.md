# Transcription instructions (Pufendorf, *De officio hominis et civis*, Lund: Junghans 1673; siglum OFF73)

You are transcribing scanned pages of a 17th-century Latin book: Samuel Pufendorf, *De officio hominis et civis juxta legem naturalem libri duo* (Lund, Adam Junghans, 1673), archive.org copy bub_gb_ogpvvNQzwfwC (a Google scan of the Rome copy). Small pages of 20–26 lines. Two books (LIBER PRIMUS, LIBER SECUNDUS), chapters (CAPUT), paragraphs numbered "§. 1.", "§. 2." … within each chapter. Front matter: title page, dedication, preface "LECTORI BENEVOLO SALUTEM", table of chapters ("ELENCHUS CAPITUM"). Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/OFF73/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore the "Digitized by Google" mark, library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, ò), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- The sign for -que after q: write "q;" ("plerisq;", "neq;", "utrinq;", "deniq;").
- A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("quã", "commodũ", "omniũ").
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obligatio-\nnis"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("OFficium", "NI receptus").
- Greek as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head line verbatim, without the page number ("LIBRI I.", "CAPUT V."). A page that opens a book or a chapter with an ornament, or a front-matter page without a head: "".
- page: printed page number as a string ("64"), or "". The text pages run 1–240; front matter is unnumbered.
- body: the text, with marker lines (each on its own line):
  - "<<LIBER n>>" before a book heading (LIBER PRIMUS → <<LIBER 1>>, LIBER SECUNDUS → <<LIBER 2>>); keep the heading lines as printed, with the author and title lines above it on the first page.
  - "<<CAPUT n>>" before a chapter heading (CAPUT PRIMUM → <<CAPUT 1>>, CAPUT XII → <<CAPUT 12>>); keep the heading and the chapter title as printed.
  - "<<§ n>>" where a numbered paragraph begins: the print opens it with "§. 5." (sometimes "§. 5," or the number alone above the text, as "§. 1." on a chapter's first page). Keep the printed number after the marker ("<<§ 5>>\n§. 5. Intellectus hominis, …"). n is the printed number. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan.
  - Front matter: "<<DEDICATIO>>" before the dedication's heading, "<<PRAEFATIO>>" before "LECTORI BENEVOLO", "<<ELENCHUS>>" before "ELENCHUS CAPITUM".
- margin: marginal notes, if any, as {"text": "..."}; usually []. notes: footnotes, if any, as {"mark": "*", "text": "..."}; usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "A 2", "B 5"), or "".
- kind: "title", "dedication", "preface", "contents", "text", "blank", "other".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, words read from context, a wrong running head), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/OFF73/s<NNNN>.json` as UTF-8 JSON:
{"vol":"OFF73","scan":49,"kind":"text","page":"3","head":"CAPUT I","body":"...","margin":[],"notes":[],"catch":"ter","sig":"A 2","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "OFF73 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
