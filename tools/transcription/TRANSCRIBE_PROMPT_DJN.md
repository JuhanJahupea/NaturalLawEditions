# Transcription instructions (Pufendorf, *De jure naturae et gentium libri octo*, Amsterdam 1688; siglum DJN88)

You are transcribing scanned pages of a 17th-century Latin book: Samuel Pufendorf, *De jure naturae et gentium libri octo* ("Editio ultima, auctior multo, et emendatior", Amstelodami, apud Andream ab Hoogenhuysen, 1688). The scan is of the photographic facsimile of 1934 (Carnegie Classics of International Law), copy of the Kansas City Public Library, Digital Library of India (archive.org in.ernet.dli.2015.88506): black-and-white images at 600 ppi. Quarto pages of about 49 lines of about 85 letters. No side notes and no footnotes: the citations stand in the text, often in italics. Many Greek quotations; a little Hebrew. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work: this printing has its own misprints, and they stay.

## The book
- Scan 74: title page. Scan 75: its blank verso (the file is already written; skip it).
- Scans 76–77: "PRÆFATIO Alteri Editioni præmiſſa. LECTORI BENEVOLO S." (the preface of 1684), in italics, with a large decorated initial. Unnumbered pages, signature "* 2".
- Scans 78–81: "LECTORI BENEVOLO S. P." (the preface of 1672), in roman, with a large decorated initial. Unnumbered pages.
- Scans 82–1009: the text, pp. 1–928 (page = scan − 81). Eight books. Each book opens with "SAMUELIS PUFENDORFII DE JURE NATURÆ ET GENTIUM LIBER …" (Book I adds "Præcognita ejus juris continens."). Each chapter opens with "CAPUT …" and a title in capitals, then a summary: numbered items in italics, in two columns divided by a vertical rule. Then § 1, which has no number and opens with a large decorated initial; then "§. 2.", "§. 3." … at the start of an indented line. A chapter can begin in the middle of a page. The text ends on p. 928 with "FINIS." and "SOLI DEO GLORIA."
- Scans 1010–1011: "INDEX CAPITUM" (pp. 929–930), in two columns.
- Running heads: on the even (left) pages "LIBRI I." … "LIBRI VIII." with the page number in the left corner; on the odd (right) pages "CAPUT I." … with the page number in the right corner. Some heads are misprinted (p. 552, scan 633, reads "CAPUT XII." where "LIBRI V." is due): copy the head as printed.

## Images
- Each page is cut in two: `/home/user/NaturalLawEditions/work/djng/img/p<NNNN>a.jpg` (upper half) and `p<NNNN>b.jpg` (lower half), NNNN = scan number, 4 digits. Read both halves of a page before you write it. Read each image once.
- The cut runs between two lines, so no line is in both halves. On scans 645, 679, 735, 789, 881, 931 and 968 the halves overlap by about one line: write that line once.
- The two columns of a summary or of the Index run on across the cut: the left column continues at the top of the lower half, left of the rule.
- The scan is black and white, of a photograph of a print: letters are often broken or filled in, and specks lie between the lines. Read the word from the letter shapes; do not invent letters the image does not show. A speck is not a comma or a full stop unless it has the shape and place of one.
- Ignore black bars at the edges and specks in the margins; mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, hîc, planè), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma. Keep "ii", "ij", "j" and "v" as printed ("iisdem", "alii", "jus", "vivat"); Pufendorf's print uses "heic" for "hic": keep it.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſitate", "ſunt"). Round s stays s. In this type ſ and f differ only by the crossbar: f has a bar through the stem on both sides, ſ a nub on the left only. Look at each one.
- The sign for -que after q: write "q;" ("cujusq;", "neq;"). A tilde or bar over a vowel standing for m or n: the vowel with a combining tilde as printed ("quã"). The sign for -us: ꝰ.
- "&" as printed (the italic ampersand, shaped like "Ɛ" or "&", is also "&"); æ and œ as printed; ct, st, ſt, ſſ and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("ſpe-\nctabat"). Do not join words.
- Italics: <i>…</i>. A tag may run across a line break ("<i>Quod enim boni rectique agitur, hone-\nſtum</i>"). Italic punctuation goes inside the tag only when it stands inside an italic passage. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("AD Philoſophiam", "POſtquam"); the indented lines beside it are ordinary lines.
- Figures: in this type the figure 1 can look like a capital I; in page numbers, § numbers, summary numbers and citations write 1 ("§. 1.", "l. 1."). Roman numerals stay letters ("CAPUT II.", "lib. IV.").
- Greek as printed, with accents and breathings as far as you can read them; ligatures and contractions as plain letters ("καὶ", "γὰρ", "τὸν"); the compendium for καί is "καὶ". In Greek, [?] for each letter you cannot read. Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("LIBRI I.", "CAPUT II."), as printed, no italic markup; "" if none (title page, the first page of a book).
- page: the printed page number as a string ("19"), or "" (the title page and the prefaces are unnumbered; p. 1 has none). Where the number is faint or missing but the page plainly has one, write "" and say so in notes_scan.
- body: the text, with marker lines, each on its own line:
  - "<<PRAEFATIO 1684>>" before "PRÆFATIO" (scan 76). "<<PRAEFATIO 1672>>" before "LECTORI BENEVOLO" (scan 78). Keep the heading lines as printed after the marker.
  - "<<P>>" before each new paragraph of the prefaces (an indented first line or a decorated initial), and before a new indented paragraph inside a § that has no § number.
  - "<<LIBER n>>" before the first line of a book heading ("SAMUELIS PUFENDORFII"), n = 1–8 in arabic figures. Keep all the heading lines as printed.
  - "<<CAPUT n>>" before the line "CAPUT PRIMUM," / "CAPUT II." …, n in arabic figures. The chapter title follows as printed.
  - "<<SUMMARIUM>>" before the chapter summary. Write the items in the order of their numbers: the whole left column first (both halves), then the right column. Each item starts on a new line and keeps its own line breaks. The number is roman type, the item italic: "1. <i>Introductio.</i>". An item that runs from the foot of the left column to the head of the right column is one item: write its continuation after it.
  - "<<§ n>>" before the line where a § begins, n in arabic figures. § 1 has no printed number: "<<§ 1>>" before the first line after the summary (the line with the decorated initial). For the others the print has "§. n." at the start of an indented line: keep it ("<<§ 2>>\n§. 2. Non autem …"). If the printed number is plainly wrong (out of sequence), write the printed number in both places and note it in notes_scan.
  - "<<INDEX>>" before "INDEX CAPITUM" (scan 1010). Write the left column, then the right column. Each entry as printed, with its page number at the end of its last line ("<i>II. De Certitudine Diſciplinarum, quæ circa Mo-\nralia verſantur.</i> 14", the roman numeral as printed); the book headings ("LIBER PRIMUS.") as lines; no LIBER or CAPUT markers there.
- margin: []. notes: []. This book has neither; if a page plainly has a side note or a footnote, write it as {"line": n, "text": "..."} or {"mark": "*", "text": "..."} and say so in notes_scan.
- catch: the catchword under the last line, at the right, or "". sig: the signature at the foot, in the middle ("A", "C 2", "Ffff", "* 2"), or "".
- kind: "title", "blank", "preface", "text", "contents", "other".
- notes_scan: anything odd (broken or filled letters read from context, a blot, a misprint you copied, a misnumbered §, a wrong running head), briefly.

## Example (the start of scan 82, p. 1; body shortened)
{"vol":"DJN88","scan":82,"kind":"text","page":"","head":"","body":"<<LIBER 1>>\nSAMUELIS PUFENDORFII\n<i>DE</i>\nJURE NATURÆ ET GENTIUM\nLIBER PRIMUS,\nPræcognita ejus juris continens.\n<<CAPUT 1>>\nCAPUT PRIMUM,\nDE ORIGINE ET VARIETATE ENTIUM MORALIUM.\n<<SUMMARIUM>>\n1. <i>Introductio.</i>\n2. <i>Vita humana temperatur per Entia moralia.</i>\n3. <i>Quid ſint Entia moralia, quæ eorum cauſa,\nqui finis?</i>\n…\n<<§ 1>>\nAD Philoſophiam primam ſpectabat, ſiquidem genuinæ ſuæ indolis\n…","margin":[],"notes":[],"catch":"ctan-","sig":"A","notes_scan":""}

## Output
Write each page to `/home/user/NaturalLawEditions/work/djng/tr/DJN88/s<NNNN>.json` as UTF-8 JSON with the keys of the example: vol, scan, kind, page, head, body, margin, notes, catch, sig, notes_scan.
Do every scan your task lists, in order. If a page's file already exists, skip that page. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "DJN88 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
