# Places to read in the print: Kames, *Principles of Equity* (Edinburgh 1778; 1767 for the Preliminary Discourse)

The text of this edition is Michael Lobban's (2014), checked against the print of 1778 (of 1767 for the Preliminary Discourse, the Notandum Bene and the contents of 1767). At each place below, archive.org's OCR of the print reads otherwise than the text. Most such places are OCR noise; a few may be real readings of the print. Only you look at the print. For each item you say what the print has at the place.

## Input (a text file, path given)

ITEMS. A place item gives:
- KEY; IMAGE: the path of a crop of the printed page: the line with the place and a line above and below it (two crops stacked, with a grey band between, where the place falls at a page break). A red line under words marks the words the OCR read at the place, or, where the OCR has no word at the place, the words either side of it.
- PRINT: the print the image is of; "in a note" where the place is in a note.
- TEXT: the text of this edition around the place, the place between ⟦ ⟧ (⟦⟧ where the text has no word and the OCR has one).
- IN QUESTION: the text's words at the place and the OCR's.

A page item (KEY p1 to p4) gives the image of the top of a page (the whole page for vol. II, p. 1), the page number this edition gives that page, and the words this edition gives as its first words.

## What to decide

Open the image with the Read tool. Find the words of TEXT in the image (the place is at or next to the red line). Read the place letter by letter. Then give:
- `line`: the line of the print that holds the place, as printed: every word, with its stops; long s as s; a hyphen at the line end kept. Where the place falls at a page break, the last line of the one page and the first line of the next, joined by " | ".
- `print`: `same` if the print has the text's words at the place and nothing more; `differs` if it has other words, more words or fewer; `unclear` if the place cannot be read.
- `reads`: for `differs`, the print's words at the place (long s as s); "" if the print has no word there.
- `note`: optional, one short sentence.

For a page item: `line` is the head line as printed (page number and running title; for vol. II, p. 1, the first heading line); `reads` is the first line of the text of the page (for vol. II, p. 1, the first line after the headings); `print` is `same` if the page number is the one given (vol. II, p. 1 has no number: the headings of Book I, Part I and Chapter VIII stand at its top) and the text begins with the words given, else `differs`, with a `note`.

Rules:
- The question is only what the print shows, not what is correct. A misprint the print plainly has is its reading.
- The OCR's reading is often noise ("id" for "ill", a word lost, a word of the line above). Do not take it on trust, and do not take the text on trust either.
- A running head, page number, catchword (a word alone at the foot of a page, repeated at the head of the next), signature (a letter and figure at the foot) or note mark (*, †, a) is not a word of the text. If the OCR's words at the place are one of these, and the text's words stand in the print, the answer is `same`.
- Long s (ſ) and s are one letter; the ct and st ligatures, and æ and ae, are not in question. Spelling, capitals, italics and apostrophes count where the item turns on them ("judgement", "convey'd").
- Spacing counts only where the item turns on it ("over board" or "overboard").
- Where the type is broken or faint, choose the reading the strokes support and say so in `note`.

## How to work

Your message names one input file and one output file. Read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"verdicts": [{"key", "line", "print", "reads", "note"}]}`, one per item, `key` copied exactly; `reads` and `note` only where needed. When done, reply with one line: items; same / differs / unclear.
