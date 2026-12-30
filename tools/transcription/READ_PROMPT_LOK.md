# Places to read in the print: Locke, *Two Treatises of Government*

The text of this edition is the Liberty Fund XML of the London edition of 1764, checked against the print of 1764. The changes layer compares it with the first edition (1690) and dates each change by the editions of 1694, 1698 and 1713. At each place below, two readings are in question. Only you look at the print. For each item you say what the print in the image has at the place.

## Input (a text file, path given)

Items. Each gives:
- KEY; IMAGE: the path of a crop of a printed page: the line with the place and a line above and below it (two crops stacked, with a grey band between, where the place falls at a page break). A red line under words marks the words the OCR read at the place or, where the OCR has no word there, the words either side of it.
- PRINT: the print the image is of (1764, or the edition of 1690, 1694, 1698 or 1713); the section of the text and "in a note" where the place is in a note.
- TEXT (1764): the 1764 text around the place, the place between ⟦ ⟧. The print of 1690 to 1713 may spell, capitalize and punctuate the words around it otherwise.
- READINGS: A and B, the two readings in question, and why. ⟦(nothing)⟧: no words at the place.

## What to decide

Open the image with the Read tool. Find the words of TEXT in the image (the place is at or next to the red line). Read the place letter by letter. Then give:
- `line`: the line of the print that holds the place, as printed: every word, with its stops; long s as s; a hyphen at the line end kept. Where the place falls at a page break, the two lines joined by " | ".
- `reads`: `A` if the print has reading A at the place, `B` if it has reading B, `other` if it has neither, `unclear` if the place cannot be read, `notfound` if the place is not in the image.
- `print`: the print's words at the place, letter by letter (long s as s); "" if the print has no word there.
- `note`: optional, one short sentence.

Rules:
- The question is only what the print shows, not what is correct. A misprint the print plainly has is its reading.
- The OCR is often noise. Do not take either reading on trust.
- For the editions of 1690 to 1713, spelling, capitals, italics and stops do not decide between A and B: "Countrey" is "country", "my self" is "myself". Decide on the words. Where A and B differ only in spelling or stops, read the letters and stops.
- For the print of 1764, s and f decide: read the letter. Long s (ſ) has a nick on the left of the stem only; f has the cross-bar through the stem. Write long s as s.
- A running head, page number, catchword (a word alone at the foot of a page, repeated at the head of the next), signature or note mark is not a word of the text.
- Where the type is broken or faint, choose the reading the strokes support and say so in `note`.

## How to work

Your message names one input file and one output file. Read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"verdicts": [{"key", "line", "reads", "print", "note"}]}`, one per item, `key` copied exactly; `note` only where needed. When done, reply with one line: items; A / B / other / unclear / notfound.
