# Checking readings of Hutcheson's Essay on the Passions, London 1742

Hutcheson's *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* was printed in London in 1728. The third edition, London 1742, is revised. The edition's text is that of 1728. A first reader copied what 1742 prints at each place below. You check each reading on the images of 1742 and correct it where it is wrong.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (text, note, footnote, title page);
- `image`: a crop of the 1742 lines at the place, under a red label; some items have `pages` instead or as well (whole pages of 1742). Use the pages where the crop does not show the whole stretch.
- `before`, `words`, `after`: the 1728 text at the place (`words` may be empty). For a footnote, `note1742` is the footnote 1742 is said to add.
- `reading`: the first reader's copy of 1742, from the first word of `before` to the last word of `after` (| marks a line end, ¶ a new paragraph). `reader_note`: the first reader's note.
- `other` (some items): what an editor's notes give as the 1742 text of the same stretch. It may be right or wrong.

## Task

Open the images with the Read tool. Find the stretch in the 1742 lines and compare it with `reading`, word by word and letter by letter. Where `other` is given, look closely at every word where `reading` and `other` differ, and say which one the print supports.

- Letters and spelling exactly as printed. Never modernize. Never correct a misprint.
- Punctuation exactly as printed: commas, semicolons, colons, full stops, question marks, brackets. Quotation marks repeated at the start of each line are typography: leave them out.
- Long s as s. Ligatures as plain letters ("ae" for æ). Capitals as printed. Italics are not marked.
- A word divided at a line end: whole, with | where the line ends; keep a printed hyphen. A new paragraph inside the stretch: ¶.
- Footnote marks (*, †) after a word: leave them out, except in a footnote item, where the footnote's own mark is kept.
- If the reading stops short of `after`, or starts after `before`, give the whole stretch.
- If 1742 has no such stretch (words dropped or rewritten), give what 1742 prints from the first word of `before` to the last word of `after`, however long, and say so in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "tn019", "verdict": "right", "reads": "", "note": ""}]}

- `verdict`: "right" (the reading is exactly what 1742 prints, | and ¶ aside), "corrected" (give the whole stretch as 1742 prints it in `reads`), or "unsure" (say why in `note`).
- `reads`: only with "corrected"; else "".
- `note`: short, or "". Where `other` is given, say in a few words whether the print has the words of `reading` or of `other` where they differ.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> unsure".
