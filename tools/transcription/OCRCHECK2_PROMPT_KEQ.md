# Second reading of places in the print: Kames, *Principles of Equity* (Edinburgh 1778; 1767 for the Preliminary Discourse)

The text of this edition is Michael Lobban's (2014), checked against the print of 1778 (of 1767 for the Preliminary Discourse, the Notandum Bene and the contents of 1767). At each place below, archive.org's OCR of the print reads otherwise than the text. A first reader looked at each place on the page image. You check the places where the first reader found the print to differ from the text, could not read it, or wrote a line that does not show the text's words, and a sample of the others. Only you and the first reader look at the print. Where the print differs, the edition will take the print's reading, misprints included: decide with care.

## Input (a text file, path given)

ITEMS, as the first reader had them, each with the first reader's answer:
- KEY; IMAGE: the path of a crop of the printed page: the line with the place and a line above and below it (two crops stacked, with a grey band between, where the place falls at a page break). A red line under words marks the words the OCR read at the place, or, where the OCR has no word at the place, the words either side of it.
- PRINT: the print the image is of; "in a note" where the place is in a note.
- TEXT: the text of this edition around the place, the place between ⟦ ⟧ (⟦⟧ where the text has no word and the OCR has one).
- IN QUESTION: the text's words at the place and the OCR's.
- FIRST READER: `same` (the print has the text's words), `differs` (with what it reads), or `unclear`; the line as the first reader read it; a note.
- DOUBT (some items): what the first reader was unsure of.
- ALSO (some items): a stop near the place, between two words the item names, where the first reader saw another stop than the text has.

A page item (KEY p1 to p4) gives the image of the top of a page (the whole page for vol. II, p. 1), the page number this edition gives it, and the words it gives as the first words of the page; the first reader gave the head line and the first line of text.

## What to decide

Open the image with the Read tool. Find the words of TEXT in the image (the place is at or next to the red line). Read the place letter by letter, with its spacing and stops. Do not trust the first reader, the text or the OCR. Then give:
- `print`: `text` if the print has the text's words at the place and nothing more; `reader` if it has what the first reader says it has (and that is not the text); `other` if it has a third reading; `unclear` if the place cannot be read.
- `reads`: for `other`, the print's words at the place (long s as s); "" if the print has no word there.
- `line`: the line of the print that holds the place, as printed (long s as s; a hyphen at the line end kept; at a page break, the two lines joined by " | ").
- `note`: optional, one short sentence; give one for every `reader` or `other` (what you see: "a turned letter", "the word is plainly absent", "the type is faint").
- `also`: only for an item with ALSO: the two words it names, as printed, with what stands between them ("creditor; but", "say? The"; "heir takes" where no stop stands). Look at the stop closely: a comma and a semicolon, a colon and a semicolon, a full stop and a question mark.

For a page item: `text` if the page number is the one given (vol. II, p. 1 has no number: the headings of Book I, Part I and Chapter VIII stand at its top) and the text of the page begins with the words given; otherwise `other`, with a note.

Rules:
- The question is only what the print shows, not what is correct. A misprint the print plainly has is its reading.
- A running head, page number, catchword (a word alone at the foot of a page, repeated at the head of the next), signature (a letter and figure at the foot) or note mark (*, †, a) is not a word of the text. If the OCR's words at the place are one of these, and the text's words stand in the print, the answer is `text`.
- Long s (ſ) and s are one letter; the ct and st ligatures, and æ and ae, are not in question. Spelling, capitals, italics and apostrophes count where the item turns on them ("judgement", "convey'd").
- Spacing counts only where the item turns on it ("over board" or "overboard").
- Where the type is broken or faint, choose the reading the strokes support and say so in `note`.

## How to work

Your message names one input file and one output file. Read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"verdicts": [{"key", "print", "reads", "line", "note", "also"}]}`, one per item, `key` copied exactly; `reads`, `note` and `also` only where needed. When done, reply with one line: items; text / reader / other / unclear.
