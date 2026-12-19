# Transcription instructions (Pufendorf, *Jus feciale divinum*, Lübeck 1695; siglum JFD95)

You are transcribing scanned pages of a 17th-century Latin book: Samuel Pufendorf, *Jus feciale divinum, sive de consensu et dissensu Protestantium exercitatio posthuma* (Lübeck 1695), archive.org copy samuelislibbarde00pufe (the Getty Research Institute copy). Small pages of about 26 lines, with short side notes in italics in the outer margin. Front matter: title page, a leaf with a motto, an address "LECTORI PIO ET CANDIDO SALUTEM" (the editors' preface, two pages), then "DE CONSENSU ET DISSENSU INTER PROTESTANTES EXERCITATIO. EPITOME": a list of the 94 §§ in italics (pp. 5–9). The text begins on p. 9 below the Epitome, with a large initial ("COntemplanti mihi …"); its paragraphs are numbered "§. 2.", "§. 3." … to 94; the first paragraph has no number. Running heads: "DE CONSENSU ET DISS." on the left pages, "INTER PROTESTANTES." on the right. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/JFD95/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore library stamps, handwriting, specks and show-through: the faint mirrored text of the other side of the leaf, often a side note, is not part of the page. Mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, è, planè), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- The sign for -que after q: write "q;" ("plerisq;", "neq;").
- A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("quã", "hominũ").
- The hooked mark the compositor sets after a word at a line end (a filler, like "videtur_," or "incommoda_,"): leave it out.
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("hu-\nmani"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("COntemplanti").
- Quotation marks the print sets beside quoted lines: write them where printed.
- Greek and Hebrew as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("INTER PROTESTANTES." or "DE CONSENSU ET DISS."), or "".
- page: printed page number as a string ("37"), or "". The front matter before p. 5 is unnumbered.
- body: the text, with marker lines (each on its own line):
  - "<<LECTORI>>" before the heading "LECTORI PIO ET CANDIDO SALUTEM"; "<<EPITOME>>" before the heading "SAMUELIS LIB. BAR. DE PUFENDORF DE CONSENSU ET DISSENSU INTER PROTESTANTES EXERCITATIO" that opens the Epitome; "<<TEXTUS>>" before the first line of the text ("COntemplanti mihi …").
  - "<<§ n>>" where a numbered paragraph begins: the print opens it with "§. 5." Keep the printed number after the marker ("<<§ 5>>\n§. 5. Ex hoc autem, …"). n is the printed number in arabic figures. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan.
  - In the Epitome, the numbers of the list stay in the text as printed ("1. Calamitatibus hominum … 2. In quarum …"); no § markers.
- margin: the side notes, as [{"line": n, "text": "..."}]: n = the 1-based body line (marker lines counted) beside which the note begins; text with its line breaks as "\n" and its hyphens as printed, italics without markup. [] if none.
- notes: footnotes, if any, as {"mark": "*", "text": "..."}; usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A 5", "C 3"), or "".
- kind: "title", "motto", "preface" (Lectori), "contents" (the Epitome), "text", "blank", "other".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, words read from context), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/JFD95/s<NNNN>.json` as UTF-8 JSON:
{"vol":"JFD95","scan":41,"kind":"text","page":"37","head":"INTER PROTESTANTES.","body":"...","margin":[],"notes":[],"catch":"tia","sig":"C 3","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "JFD95 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
