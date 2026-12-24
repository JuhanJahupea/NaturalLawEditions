# Reading the French of Mackintosh's *Vindiciae Gallicae* (London 1791) on the page images

The input file lists ITEMS. Each item is a stretch of the printed text: mostly French quotations and titles, some single French words in the English. For each item you get the words where it starts (FROM) and ends (TO), the words before it in our text (to find the place), and one or more IMAGES: crops of the page from two copies of the same printing. Copy 1 is the one to read; copy 2 helps where copy 1 is faint or damaged.

For each item, transcribe the printed text from FROM to TO, letter by letter, exactly as printed.

- Accents: give every accent the print has, and none it lacks. The print often leaves accents out ("premiere", "prejugés", "Generaux") or puts them where modern French does not. Do not correct, modernize or complete anything. This is the point of the work.
- Spelling, letters, punctuation and the spaces between words as printed, misprints included ("tous le sentiments", "parles").
- Write long s as s. Write the ligatures æ and œ as printed. Write capitals and small capitals as capitals. Ignore italics.
- Ignore the quotation marks the print repeats at the start of each line of a quotation. Keep the opening and closing quotation marks of the quotation itself, and give them as “ ” and ‘ ’; an apostrophe as ’.
- A word divided at the end of a line: join it and drop the hyphen; keep the hyphen only of a word that has one (peut-être).
- Where a letter or accent cannot be made out in either copy, give your best reading and say so in `unsure`. Where the two copies differ, read copy 1 and say how copy 2 differs in `copies_differ`.

## How to work

Read the input file with the Read tool, then each image with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"items": [{"id": "F01", "reading": "the printed text", "unsure": "", "copies_differ": ""}]}`, one entry per item, in the order of the input.

Reply with one line: items read, items with something unsure.
