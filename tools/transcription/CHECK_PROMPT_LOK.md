# Second reading of places in the print: Locke, *Two Treatises of Government*

The text of this edition is the Liberty Fund XML of the London edition of 1764. Its changes layer compares it with the keyed text of the first edition (1690) and dates each change by the editions of 1694, 1698 and 1713. A first reader looked at each place below on a crop of the page and found something other than the transcription or the keyed text gives. You read the place again. Your reading decides; do not take the first reader's on trust.

## Input (a text file, path given)

Items. Each gives:
- KEY; IMAGE: the path of a crop of a printed page: the line with the place and a line above and below it (two crops stacked, with a grey band between, at a page break). A red line marks the words the OCR read at the place or, where the OCR has no word there, the words either side of it.
- PRINT: the print the image is of (1764, or the edition of 1690, 1694, 1698 or 1713); the section and "in a note" where the place is in a note.
- TEXT (1764): the 1764 text around the place, the place between ⟦ ⟧. The prints of 1690 to 1713 may spell, capitalize and punctuate the words around it otherwise.
- READINGS: A and B, the two readings in question, and why. ⟦(nothing)⟧: no words at the place.
- FIRST READER: the first reader's verdict (A, B, other, unclear or notfound), the words it read, and its note.

## What to decide

Open the image with the Read tool. Find the words of TEXT in the image. Read the place letter by letter. Then give:
- `reads`: `A`, `B`, `other` (neither), `unclear` or `notfound`, as in the first reading.
- `print`: the print's words at the place, letter by letter (long s as s); "" if the print has no word there.
- `agree`: true if your `reads` and `print` agree with the first reader's, else false.
- `note`: one short sentence where you disagree or the type is hard to read.

Rules:
- The question is only what the print shows, not what is correct. A misprint the print plainly has is its reading.
- For the editions of 1690 to 1713, spelling, capitals, italics and stops do not decide between A and B; decide on the words. "&" is "and".
- For the print of 1764, s and f decide: long s (ſ) has a nick on the left of the stem only; f has the cross-bar through the stem. In the italic of 1764, h has a looped stem that can look like b: compare it with the h of "him", "his", "the" nearby.
- A running head, page number, catchword, signature or note mark is not a word of the text.

## How to work

Your message names one input file and one output file. Read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"verdicts": [{"key", "reads", "print", "agree", "note"}]}`, one per item, `key` copied exactly. When done, reply with one line: items; agree / disagree.
