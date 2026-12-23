# Transcription instructions (Pufendorf, *De statu imperii Germanici*, "Veronae, apud Franciscum Giulium" 1667; siglum PSI67)

You are transcribing photographed pages of a 17th-century Latin book: Severinus de Monzambano (Samuel Pufendorf), *De statu imperii Germanici ad Laelium fratrem, dominum Trezolani, liber unus* ("Veronae, apud Franciscum Giulium", 1667), the copy of the Staatsbibliothek zu Berlin (PPN575569220). A small book of about 23 lines a page, without side notes or footnotes. Front matter: title page (scan 7), its blank verso with library stamps (scan 8), a letter "LÆLIO DE MONZAMBANO TREZOLANI Domino, SEVERINUS DE MONZAMBANO S. P. D." (scans 9–28, unnumbered pages, running head "EPISTOLA."), and "INDEX CAPITVM." (scans 29–30). The text runs from p. 1 (scan 31) to p. 234 (scan 264): a title "SEVERINI DE MONZAMBANO VERONENSIS DE STATV IMPERII GERMANICI AD LÆLIVM Fratrem, Dominum TREZOLANI, LIBER UNUS." (small capitals) and then eight chapters, "CAPVT I." to "CAPVT VIII.", each with an italic title and paragraphs numbered "§. 1.", "§. 2." … Running heads: "De Statu Imperij Germanici," on the left (even) pages, "CAPVT I." etc. on the right (odd) pages, with the page number in the outer corner. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work: this printing has its own misprints (p. 2 "Cherſoneſi Cimbricæ patrem" for "partem"), and they stay.

## Images
- Page image: `/home/user/NaturalLawEditions/work/pufendorf_statu/img/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Each image is cut from a photograph of the open book to one page. Read it once.
- The paper is thin: the text of the other side of the leaf shows through, faint and mirrored, between the lines and in the margins (on p. 2 a mirrored "A" at the foot is the signature of p. 1). Show-through is never part of the page. Only the dark, upright letters are.
- At the left or right edge a strip of the facing page, the gutter or the binding may remain: letters cut by the edge of the image that belong to another page are not part of the page.
- Ignore library stamps, shelfmarks, handwriting and specks. Mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (hodiè, ferè, à, planè, quàm), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma. Keep "ij" and "j" as printed ("Imperij", "ijs"), and V for U in capitals ("CAPVT", "STATV").
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium", "ſub"). Round s stays s.
- The sign for -que after q: write "q;" ("plerisq;", "neq;").
- A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("cõſtat", "quã").
- The hooked mark the compositor sets after a word or a comma at a line end: leave it out.
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ter-\nmini"). Do not join words.
- Italics: <i>…</i> (book titles, names, quoted words, the chapter titles). Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("GERMANIA Magna", "POſtquam"); the indented lines beside it are ordinary lines.
- Figures: in this type the figure 1 looks like a capital I; in page numbers, § numbers and dates write 1 ("§. 1.", "1667"). Roman numerals stay letters ("CAPVT II.", "Carolus V.").
- Greek as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("De Statu Imperij Germanici," / "CAPVT II." / "EPISTOLA."), as printed, no italic markup; "" if none.
- page: printed page number as a string ("37"), or "". The title page, the letter and the index are unnumbered; p. 1 has its number in the corner above the title.
- body: the text, with marker lines (each on its own line):
  - "<<EPISTOLA>>" before the heading "LÆLIO DE MONZAMBANO …" of the letter (scan 9).
  - "<<INDEX>>" before "INDEX CAPITVM." (scan 29). In the index, write each entry as printed, with its page number at the end of its last line ("<i>De origine Imperii Germa-\nnici.</i> 1"); the chapter numbers ("I.", "II." …) stay as printed; no CAPUT markers there.
  - "<<TEXTUS>>" before the first line of the title on p. 1 ("SEVERINI DE MONZAMBANO").
  - "<<CAPUT n>>" before the line "CAPVT I." etc.; n in arabic figures (1–8). The chapter title follows as printed, in <i>…</i>.
  - "<<§ n>>" before the line where a numbered paragraph begins: the print opens it with "§. 1.", "§. 2." … (in the line, before it on a line of its own, or in the margin beside a decorated initial). Keep the printed number in the text ("<<§ 1>>\n§. 1. POſtquam igitur ſemel ope Fran-"). Where "§. 1." stands on a line of its own, it is that line. n is the printed number in arabic figures. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan.
- margin: side notes as [{"line": n, "text": "..."}], n = the 1-based body line (marker lines counted) beside which the note begins. This book has none: [] unless a page plainly has one.
- notes: footnotes, as {"mark": "*", "text": "..."}; [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "A 2", "* 2"), or "". Both are dark and upright; a mirrored letter at the foot is show-through.
- kind: "title", "blank", "letter" (the Epistola), "contents" (the Index), "text", "other".
- notes_scan: anything odd (faint, cropped edge, a blot, words read from context, a misprint you copied), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/pufendorf_statu/tr/PSI67/s<NNNN>.json` as UTF-8 JSON:
{"vol":"PSI67","scan":32,"kind":"text","page":"2","head":"De Statu Imperij Germanici","body":"...","margin":[],"notes":[],"catch":"cam","sig":"","notes_scan":""}
Do every scan your task lists, in order. If a page's file already exists, skip that page. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "PSI67 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
