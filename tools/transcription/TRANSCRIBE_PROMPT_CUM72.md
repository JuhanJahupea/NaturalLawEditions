# Transcription instructions (Cumberland, *De legibus naturae*, London 1672; siglum CUM72)

You are transcribing scanned pages of a 17th-century Latin book: Richard Cumberland, *De legibus naturae disquisitio philosophica* (London, E. Flesher for N. Hooke, 1672), archive.org copy delegibusnaturae00cumb (the Berkeley copy). Quarto pages of about 30 lines. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Front: imprimatur; title page; dedication "HONORATISSIMO ... ORLANDO BRIDGEMAN" (running head "Epiſtola Dedicatoria.", signed "R. C."); "ALLOQUIUM AD LECTOREM" (signed "H. B."); "CONTENTA", a summary of each chapter, mostly in italic, with chapter headings "CAP. II." and references "Sect. 11, 12.".
- Text: nine chapters. The first page carries the work's title ("DE LEGIBUS NATURÆ ... Refutatio.") above "CAP. I." and the chapter title in italics ("De Natura Rerum."). Later chapters open with "CAPUT II." or "CAP. II." and an italic title.
- §§: numbered in Roman numerals through each chapter, at the start of a paragraph: "§. IV. Quamquam autem ...". The first § of a chapter is often unnumbered.
- Quotations are marked by inverted commas at the start of every line ("“ Benevolentia max-" / "“ ima ſingulorum ..."). Italics mark names and quoted words.
- Last: "FINIS."; then a page "Errata in Prolegomenis noſtris." and "Errata ſic Corrige.".

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/CUM72/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore library stamps, bookplates, handwriting, show-through and specks; mention odd ones in notes_scan.
- Where letters are lost in the gutter or at a cropped edge, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note the lines in notes_scan.

## Diplomatic rules
- Keep original spelling (authoritas, fœlicitas, caeteri), accents (è, à, ò, ù, â, ì as printed: "verò", "quàm", "Naturâ"), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- The -que abbreviation "q;" as printed: "atq;", "eáq;", "omniúmq;". Do not expand it.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- "&" and "et" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Inverted commas at the start of a line: write “ followed by a space where printed ("“ ima ſingulorum"), on every line that has one.
- Square brackets printed in the text: keep them, as "[Amor]". Your own marks of doubt (below) are the only other brackets.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ube-\nriùs"). Do not join words.
- Italics: <i>…</i>. Where a passage is set in italic and a few words in roman, close the tag before the roman words and open it after them. Small capitals and capitals: as capital letters, no markup. A large initial is written as a normal capital joined to its word ("QUamquam").
- Greek as printed, with accents and breathings as far as you can read them; ligatures and abbreviations as plain letters. Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.

## Zones
- head: running head line verbatim, without the page number ("De Natura Rerum.", "Contenta.", "Epiſtola Dedicatoria.", "Conſectaria."). A page without a head: "".
- page: printed page number as a string ("24"), or "".
- body: the text, with marker lines (each on its own line):
  - "<<DEDICATIO>>" before the dedication's first line; "<<ALLOQUIUM>>" before "ALLOQUIUM"; "<<CONTENTA>>" before "CONTENTA."; "<<ERRATA>>" before "Errata in Prolegomenis noſtris.".
  - "<<P>>" before each new paragraph of the dedication, the Alloquium and the Contenta (an indented first line).
  - In the Contenta only: "<<CONT n>>" before each chapter heading ("CAP. II." → <<CONT 2>>), and before the first paragraph on the first page (<<CONT 1>>).
  - "<<CAPUT n>>" before a chapter heading in the text (CAP. V. → <<CAPUT 5>>); keep the heading and the chapter title as printed (on the first page, keep the work's title lines above it).
  - "<<§ n>>" on its own line before a paragraph that opens with a § number, n in Arabic figures ("§. IV. Quamquam" → "<<§ 4>>\n§. IV. Quamquam"). If the printed number is out of sequence, still write the printed number and say so in notes_scan.
  - "<<P>>" before any other new paragraph of the text (an indented line that opens without a § number).
- margin: marginal notes, if any, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the note's first line stands. Keep its own line breaks as "\n". Usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("B", "c 2"), or "".
- kind: "title", "imprimatur", "dedication", "alloquium", "contents", "text", "errata", "blank", "other".
- notes_scan: anything odd (faint, gutter loss, cropped edge, words read from context, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/CUM72/s<NNNN>.json` as UTF-8 JSON:
{"vol":"CUM72","scan":40,"kind":"text","page":"4","head":"De Natura Rerum.","body":"...","margin":[],"catch":"","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "CUM72 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
