# Transcription instructions (Cumberland, *De legibus naturae*, London 1672, the Prolegomena; siglum CUM72M)

You are transcribing scanned pages of a 17th-century Latin book: Richard Cumberland, *De legibus naturae disquisitio philosophica* (London, E. Flesher for N. Hooke, 1672), archive.org copy delegibusnatura00cumbgoog (the University of Michigan copy, a Google scan in black and white). You transcribe only the PROLEGOMENA, which the Berkeley copy lacks: quarto pages of about 34 lines, set in italic, with roman type for names and emphasis. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- The Prolegomena stand between the "CONTENTA" and Caput I. The first page opens with the heading "PROLEGOMENA." The pages carry the running head "Prolegomena." and no page numbers.
- §§: numbered in Roman numerals at the start of a paragraph: "§. II. Nec tamen ...". The first § is numbered "§. I.".
- Quotations may be marked by inverted commas at the start of every line.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/CUM72M/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore library stamps, Google marks, handwriting, show-through and specks; mention odd ones in notes_scan.
- Where letters are lost in the gutter or at a cropped edge, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note the lines in notes_scan.

## Diplomatic rules
- Keep original spelling (authoritas, fœlicitas, caeteri), accents (è, à, ò, ù, â, ì as printed: "verò", "quàm", "Naturâ"), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- The -que abbreviation "q;" as printed: "atq;", "eáq;", "omniúmq;". Do not expand it.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- "&" and "et" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Inverted commas at the start of a line: write “ followed by a space where printed ("“ ima ſingulorum"), on every line that has one.
- Square brackets printed in the text: keep them, as "[Amor]". Your own marks of doubt (below) are the only other brackets.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ube-\nriùs"). Do not join words.
- Italics: <i>…</i>. The Prolegomena are set in italic: wrap the italic text in <i>…</i> and close the tag before roman words (names, emphasis), opening it again after them. Small capitals and capitals: as capital letters, no markup. A large initial is written as a normal capital joined to its word ("QUamquam").
- Greek as printed, with accents and breathings as far as you can read them; ligatures and abbreviations as plain letters. Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.

## Zones
- head: running head line verbatim, without the page number ("De Natura Rerum.", "Contenta.", "Epiſtola Dedicatoria.", "Conſectaria."). A page without a head: "".
- page: printed page number as a string ("24"), or "".
- body: the text, with marker lines (each on its own line):
  - "<<PROLEGOMENA>>" before the heading "PROLEGOMENA.".
  - "<<§ n>>" on its own line before a paragraph that opens with a § number, n in Arabic figures ("§. IV. Quamquam" → "<<§ 4>>\n§. IV. Quamquam"). If the printed number is out of sequence, still write the printed number and say so in notes_scan.
  - "<<P>>" before any other new paragraph (an indented line that opens without a § number).
- margin: marginal notes, if any, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the note's first line stands. Keep its own line breaks as "\n". Usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("B", "c 2"), or "".
- kind: "prolegomena", "blank", "other".
- notes_scan: anything odd (faint, gutter loss, cropped edge, words read from context, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/CUM72M/s<NNNN>.json` as UTF-8 JSON:
{"vol":"CUM72M","scan":40,"kind":"prolegomena","page":"","head":"Prolegomena.","body":"...","margin":[],"catch":"","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "CUM72M <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as a range>; problems: <none, or scans and what>".
