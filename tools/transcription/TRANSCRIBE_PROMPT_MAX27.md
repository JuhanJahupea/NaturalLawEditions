# Transcription instructions (Cumberland, *A Treatise of the Laws of Nature*, tr. John Maxwell, London 1727; siglum MAX27)

You are transcribing scanned pages of an 18th-century English book: Richard Cumberland, *A Treatise of the Laws of Nature*, made English from the Latin by John Maxwell (London 1727), archive.org copy treatiseoflawsof00cumbuoft (York University). Quarto pages of about 45 lines, with summaries in the outer margin and footnotes in small type. The transcription serves as a reading text beside the Latin: you transcribe only the main text, as flowing paragraphs. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- "THE CONTENTS" (a summary of each chapter, headed "CHAP. I." etc.); "THE INTRODUCTION"; nine chapters, each opening with "CHAP. I." and a title ("Of the Nature of Things.").
- §§: numbered in Roman numerals at the start of a paragraph: "§ XI. But what Mr. Hobbes ...". The first § of a chapter is often unnumbered.
- Marginal summaries (Maxwell's) and footnotes marked *, †, ‡, **, †† (Latin quotations and Maxwell's remarks): leave both out.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/MAX27/p<NNNN>.jpg` (NNNN = scan number, 4 digits): the whole scanned page, margins included. Read it once.
- Ignore library stamps, handwriting, show-through and specks. A marginal summary may be cut at the image's edge: it is left out anyway.

## Rules
- Keep the spelling, capitalization and punctuation of the print ("prov'd", "establish'd", "Happiness", "Self-Preservation"). Long s is written as s. Ligatures as plain letters; æ and œ as printed.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup.
- Write each paragraph as one line: join the printed lines with a space. Rejoin a word broken by a hyphen at a line-end ("af-\nfirm" → "affirm"); keep the hyphen of a compound broken at its hyphen ("Self-\nPreservation" → "Self-Preservation").
- Inverted commas repeated at the start of each printed line of a quotation (“ or ") are line marks, not text: drop every one of them except the mark where the quotation opens; keep the closing mark where printed. Check each paragraph for them before you write the file.
- Footnote marks in the text (*, †, ‡, **, ††, *.*): leave them out.
- A paragraph that runs over to the next page: end the page where the page ends, mid-sentence if need be; the next page starts without a marker.
- Greek and Latin words in the text: as printed. Illegible: [?] for one character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head verbatim, without the page number ("Of the Nature of Things. Chap. 1.", "The Introduction.", "The CONTENTS."). A page without a head: "".
- page: printed page number as a string ("50", "xii"), or "".
- body: the paragraphs, one per line, with marker lines (each on its own line):
  - "<<CONTENTS>>" before "THE CONTENTS"; in the Contents, "<<CONT n>>" before each chapter heading ("CHAP. II." → <<CONT 2>>).
  - "<<INTRODUCTION>>" before "THE INTRODUCTION".
  - "<<CHAP n>>" before a chapter heading (CHAP. V. → <<CHAP 5>>); keep the heading and the title as printed, each on its own line.
  - "<<§ n>>" on its own line before a paragraph that opens with a § number, n in Arabic figures ("§ XI. But" → "<<§ 11>>\n§ XI. But"). If the printed number is out of sequence, still write the printed number and say so in notes_scan.
- catch: the catchword under the last line, or "".
- kind: "contents", "introduction", "text", "blank", "other".
- notes_scan: anything odd (faint, cropped, words read from context, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/MAX27/s<NNNN>.json` as UTF-8 JSON:
{"vol":"MAX27","scan":254,"kind":"text","page":"50","head":"Of the Nature of Things. Chap. 1.","body":"<<§ 11>>\n§ XI. But what Mr. <i>Hobbes</i> thinks ...","catch":"Universe,","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "MAX27 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per chapter>; problems: <none, or scans and what>".
