# Reading stops in the print: Kames, *Principles of Equity* (Edinburgh 1778; 1767 for the Preliminary Discourse)

The text of this edition is Michael Lobban's (2014). Its stops (commas, semicolons, colons, full stops, question marks) follow a later printing in some places. The edition takes the stops of the print. At each place below, the OCR of the print suggests that the print has another stop than the text, or none where the text has one, or one where the text has none. You read the place on the page image.

## Input (a text file, path given)

ITEMS, each with:
- KEY; IMAGE: the path of a crop of the printed page: the line with the place and a line above and below it (two crops stacked, with a grey band between, where the place falls at a page break). Red lines mark the two words.
- PRINT: the print the image is of; "in a note" where the place is in a note.
- TEXT: the text of this edition around the place. The gap between the two words stands between ⟦ ⟧, with the text's stop in it, if any.
- IN QUESTION: the two words, and the stop the text has between them.

## What to give

Open the image with the Read tool. Find the two words (under the red lines). Look closely at what stands between them: right after the first word, on the baseline (or after a closing quotation mark or a note mark), or at the end of the line where the second word begins the next line. Then give:
- `print`: `same` if the print has the text's stop there (or none, where the text has none); `differs` if it has another stop or none; `unclear` if you cannot tell.
- `reads`: the two words as printed, with what stands between them, long s as s: "creditor; but", "say? The", "heir takes" where no stop stands. Where the first word is divided at the line end, give it whole.
- `note`: optional, one short sentence: what you see where it is not plain ("the stop is blotted", "a speck, not a stop", "a note mark * follows the comma").

How to tell the stops apart:
- A full stop is a round dot on the baseline. In this type it can be heavy and look a little like a comma. A comma has a tail that curves below the baseline.
- A semicolon is a dot above a comma. A colon is two dots, one above the other. Look for the upper dot. It is often fainter than the lower mark.
- A question mark and an exclamation mark stand as tall as the letters.
- Specks, show-through from the other side of the leaf and marks in the margin are not stops. A stop sits close after the letter, at the same height in every line.
- A hyphen, a dash, a quotation mark, a parenthesis or a note mark (*, †, ‡, a) is not a stop. Give it in `reads` as printed, but judge only the stop.

## How to work

Your message names one input file and one output file. Read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"verdicts": [{"key", "print", "reads", "note"}]}`, one per item, `key` copied exactly, `note` only where needed. When done, reply with one line: items; same / differs / unclear.
