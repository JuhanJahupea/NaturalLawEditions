# Checking readings of Millar's Historical View, London 1787 and London 1790

Millar's *Historical View of the English Government* was printed in London in 1787, in 1790 and in 1803. The edition's text is that of 1803. A first reader copied a stretch of 1787 and of 1790 at each place below. You check both readings on the image and correct them where they are wrong.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` (the text or a footnote), `image` (crops with red labels "1787" and "1790", sometimes "1803"), `before`, `words`, `after` (the 1803 text at the place; `words` may be empty), `reading1787` and `reading1790` (the first reader's copies, from the first word of `before` to the last word of `after`; "" where the reader had none) and `reader_note`. Some items have `pages`: images of whole pages of 1787 and 1790 (the leaf and its neighbours). Open them where the crops do not show the place.

Where a reading is "", find the stretch yourself on the pages and give it with "corrected". If the print has no such passage (a note or sentence added later, or one it words otherwise), give "corrected" with what it prints in its place, or "absent" if it prints nothing there, and say so in `note`.

## Task

Open the image with the Read tool. Find the stretch in the lines of each print and compare it with the reading, letter by letter, above all at `words`.

- Letters and spelling exactly as printed: "connexion", "enterprize", "houshold". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters ("ae" for æ). A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Punctuation and italics are not checked. Footnote marks are left out.
- Do not trust the readings or the 1803 text: the first reader may have copied the 1803 words where a print has others.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "h0012", "verdict1787": "right", "reads1787": "", "verdict1790": "corrected", "reads1790": "the whole stretch as 1790 prints it", "note": ""}]}

- `verdict1787`, `verdict1790`: "right", "corrected" (give the whole stretch as that print has it in `reads1787` or `reads1790`), "absent" (the print has nothing at this place: say in `note` what it has around it), "unsure" (say why in `note`), or "none" (the print is not in the images).
- `reads1787`, `reads1790`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> unsure".
