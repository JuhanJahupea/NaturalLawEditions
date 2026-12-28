# Checking readings of Millar's Ranks, London 1779

Millar's *Origin of the Distinction of Ranks* was printed in London in 1779 and in Edinburgh in 1806. The edition's text is that of 1806. A first reader copied a stretch of 1779 at each place below. You check the reading on the image and correct it where it is wrong.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` (the text or a footnote), `image` (crops with red labels: "1779"; "1781", a reissue of the same printing, to be used where 1779 is faint; sometimes "1806"), `before`, `words`, `after` (the 1806 text at the place; `words` may be empty), `reading` (the first reader's copy of 1779 from the first word of `before` to the last word of `after`; "" where the reader did not find it) and `reader_note`. Some items have `pages`: images of whole pages of 1779 (the leaf and its neighbours) and of 1781. Open them where the crops do not show the place.

Where `reading` is "", find the stretch yourself on the pages and give it with "corrected". If 1779 has no such passage (a note or sentence 1806 added, or one 1779 words otherwise), give "corrected" with what 1779 prints in its place, or "absent" if it prints nothing there, and say so in `note`.

## Task

Open the image with the Read tool. Find the stretch in the 1779 lines and compare it with `reading`, letter by letter, above all at `words`.

- Letters and spelling exactly as printed: "superiour", "cloathing", "connexion". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters. A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Punctuation and italics are not checked. Footnote marks are left out.
- Do not trust `reading` or the 1806 text: the first reader may have copied the 1806 words where 1779 prints others.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "r005", "verdict": "right", "reads": "", "note": ""}]}

- `verdict`: "right" (the reading is right in its words and letters), "corrected" (give the whole stretch as 1779 prints it in `reads`), "absent" (1779 has nothing at this place: say in `note` what it has around it), or "unsure" (say why in `note`).
- `reads`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> right, <n> corrected, <n> unsure".
