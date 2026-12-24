# Reading footnote marks in Millar's Ranks, Edinburgh 1806

The print of 1806 marks its footnotes with *, †, ‡, §, ‖ and ¶. A mark stands after a word in the text (the anchor) and again at the start of the note at the foot of the page. You read which mark the print has at each anchor and at each note.

## Input

A JSON file with `pages`. Each page has `page` (the printed number), `image`, and `items`, one per note on that page, in the order of the anchors. Each item has:
- `key`; `label` (A1 / N1: the crops of the image labelled A1 and N1 belong to it);
- `before`: the words of the text just before the anchor; `start`: the first words of the note.

The image stacks crops of the page under red labels: A1, A2 ... show the lines of each anchor (the mark follows the last word of `before`; it may stand at the start of the next line); N1, N2 ... show the first line of each note. A crop may be missing; then the image ends with the whole page. Some pages also have `pages`: images of the whole page in the Mumbai copy and in a second copy ("Google copy"). Open them too: find each anchor and note there where the crops do not show it, and use the second copy where the first is obscured.

## Task

Open each image with the Read tool. For each item, find the anchor (after the last words of `before`) and the note (beginning with `start`), and read the mark printed at each.

- Marks: * (asterisk), † (dagger: one cross-bar), ‡ (double dagger: two cross-bars), § (section), ‖ (two upright strokes), ¶ (pilcrow). Write the mark itself.
- Look closely: † and ‡ differ only in the number of cross-bars; a faint * can look like a speck.
- Write "none" if no mark is printed there, "?" if the place is in the image but the mark cannot be read, "not found" if the place is not in the image.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"marks": [{"key": "C1.1.48#0", "anchor": "*", "note": "*", "remark": ""}]}

`remark`: short, or "" (for example "the note starts on the next page", "the anchor is on the line above").

Do every item of every page, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> pages, <n> marks read, <n> ? or not found".
