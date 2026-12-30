# Checking readings of Mackintosh's Vindiciae Gallicae, 1st and 2nd editions

Mackintosh's *Vindiciae Gallicae* was printed in London in April 1791 (1st edition), July 1791 (2nd edition, corrected) and August 1791 (3rd edition, with additions). The edition's text is that of the 3rd. A first reader copied a stretch of the 1st and of the 2nd at each place below. You check both readings on the images and correct them where they are wrong.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text or a footnote);
- `image`: crops with red labels "1st ed." and "2nd ed.";
- `pages1st`, `pages2nd` (some items only): images of whole pages of that print. The crop missed the place, or cut a line, or the place runs onto the next page. Read the place on these pages (a footnote is at the foot of the page);
- `before`, `words`, `after`: the 3rd edition's text at the place (`words` may be empty);
- `reading1st`, `reading2nd`: the first reader's copies, from the first word of `before` to the last word of `after` ("" where the reader had none); `reader_note`.

Two items have `task` "copy" and `what` in place of `before`, `words`, `after`: check the copy of what `what` describes on the pages, in the same way.

Where a reading is "", find the stretch yourself and give it with "corrected". If the print has no such passage (a note or sentence added later), give "corrected" with what it prints in its place, or "absent" if it prints nothing there, and say so in `note`.

## Task

Open the images with the Read tool. Find the stretch in the lines of each print and compare it with the reading, letter by letter, above all at `words`.

- Letters and spelling exactly as printed: "honour" or "honor", "encrease", "falshood", "connexion". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters ("ae" for æ). A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Punctuation and italics are not checked. Footnote marks are left out.
- Do not trust the readings or the 3rd's text: the first reader may have copied the 3rd's words where a print has others.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "v0012", "verdict1st": "right", "reads1st": "", "verdict2nd": "corrected", "reads2nd": "the whole stretch as the 2nd prints it", "note": ""}]}

- `verdict1st`, `verdict2nd`: "right", "corrected" (give the whole stretch as that print has it in `reads1st` or `reads2nd`), "absent" (the print has nothing at this place: say in `note` what it has around it), "unsure" (say why in `note`), or "none" (the print is not in the images).
- `reads1st`, `reads2nd`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> unsure".
