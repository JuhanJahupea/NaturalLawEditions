# Transcription instructions (Grotius, *De jure belli ac pacis*, Amsterdam: Blaeu 1646; siglum JBP46)

You are transcribing scanned pages of a 17th-century Latin book: Hugo Grotius, *De iure belli ac pacis libri tres* (Amsterdam, Johannes Blaeu, 1646, "Editio nova cum Annotatis Auctoris"), archive.org copy bub_gb_9GTcjhD3wRgC (a Google scan of the Naples copy). Octavo pages of about 40 lines, with citations in the margin, Greek quotations and the author's annotations. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Front: title page; dedication "LVDOVICO XIII ... REGI. HVGO GROTIVS."; "PROLEGOMENA" (paragraphs without numbers); "Annotata ad Prolegomena".
- Three books (LIBER PRIMVS, SECVNDVS, TERTIVS), chapters ("CAPVT I." and a title). Each chapter opens with a summary of its §§ in italics, often in two columns. The §§ follow, numbered in Roman numerals at the start of a line ("II.", "XVII."); § I usually has no number and opens with a large initial. Inside a § the print sometimes numbers parts "1.", "2.".
- An asterisk "*" in the text points to an annotation. The annotations follow at the end of each chapter, under a heading such as "Annotata ad Caput I." or "ANNOTATA": each begins with a lemma (the words annotated, in italics) closed by "]", and the § it belongs to stands in the margin ("§. XVI").

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/JBP46/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore the "Digitized by Google" mark, library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe"). Round s stays s.
- "q;" for the -que sign; a tilde or bar over a vowel for m or n: the vowel with a combining tilde ("quã"); the sign for -us: ꝰ. "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters. V for U in capitals as printed ("CAPVT", "IVRE").
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obliga-\ntio"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("CONTROVERSIÆ", "GRavis").
- Greek as printed, with accents and breathings as far as you can read them; ligatures and abbreviations as plain letters ("καὶ", "γὰρ"). Hebrew: as printed, or [Hebrew] if you cannot read it.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess. In Greek, [?] for each letter you cannot read.
- Asterisks "*" stay where the print has them.

## Zones
- head: running head line verbatim, without the page number ("DE IVRE BELLI", "AC PACIS, LIB. I.", "PROLEGOMENA."). A page without a head: "".
- page: printed page number as a string ("9"), or "".
- body: the text, with marker lines (each on its own line):
  - "<<DEDICATIO>>" before the dedication's heading; "<<PROLEGOMENA>>" before the Prolegomena's heading.
  - "<<LIBER n>>" before a book heading (keep the heading lines as printed, with the author and title lines above it).
  - "<<CAPUT n>>" before a chapter heading (CAPVT XII → <<CAPUT 12>>); keep the heading and the chapter title as printed.
  - "<<SUMMARIUM>>" before the chapter's summary. Write the summary items one after another in the order of their numbers (left column first, then the right column), each item starting on a new line, with its line breaks.
  - "<<§ n>>" where a § begins, n in Arabic figures ("XVII." → <<§ 17>>). Keep the printed number after the marker ("<<§ 17>>\nX V I I. Cum ergo ..." becomes "<<§ 17>>\nXVII. Cum ergo ..."; write the Roman number without the print's spaces). § I, which has no printed number: "<<§ 1>>" before its first line.
  - "<<P>>" before each new paragraph of the dedication and the Prolegomena (an indented first line).
  - "<<ANNOTATA>>" before the heading of a chapter's annotations (or of the Prolegomena's); "<<NOTA>>" before each annotation. Write the annotation as printed, lemma and "]" included.
- margin: the marginal notes, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the note's first line stands. Keep the note's own line breaks as "\n". The § references in the margin of the annotations ("§. XVI") are margin notes too.
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "A 5"), or "".
- kind: "title", "dedication", "prolegomena", "text", "annotations", "blank", "other". A page with text and annotations: "text".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, words read from context, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/JBP46/s<NNNN>.json` as UTF-8 JSON:
{"vol":"JBP46","scan":41,"kind":"text","page":"9","head":"AC PACIS, LIB. I.","body":"...","margin":[{"line":12,"text":"Pſal. xix."}],"catch":"AN-","sig":"A 5","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "JBP46 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
