# Finding and checking places in Millar's Ranks, London 1771 and 1773

Millar's *Observations concerning the Distinction of Ranks in Society* was first printed in London in 1771, and again, "greatly enlarged", in London in 1773. The edition's text is that of 1806, after Millar's revision of 1779. A first reader copied what 1771 or 1773 prints at places where they may differ from 1806. You find the places the first reader could not find, and you check a sample of the first reader's copies.

The film of 1771 shows the facing page through the paper: read the dark letters, not the faint mirrored ones.

## Input

A JSON file with `items`. Each item has `key`, `kind` and `images` (one or more images with red labels; open each with the Read tool; a whole page may come in two parts).

### kind "find"

The images are whole pages of London 1771. `places` lists places that should stand on these pages. Each has `key`, `unit`, `where` (the text or a footnote), `before`, `words`, `after` (the 1806 text; `words` may be empty) and sometimes `draft` (what the OCR of another printing of 1771, Dublin, has between `before` and `after`; often wrong).

For each place, find `before` and `after` on the pages and copy the stretch from the first word of `before` to the last word of `after`, exactly as 1771 prints it. 1771 often words the passage otherwise: then copy what 1771 has from the nearest words of `before` it shares to the nearest words of `after` it shares, and say in `note` what it lacks. If the pages show the paragraph but 1771 has nothing like the place, say "absent" and copy in `note` the sentence 1771 has there. If the place is not on these pages, say "not on these pages".

### kind "find73"

The image is a strip of London 1773. Copy the stretch from the first word of `before` to the last word of `after` as 1773 prints it, as for "find".

### kind "check-place" and "check-passage"

The first reader's copy is in `reading1771` (and `reading1773` where the image has a "London 1773" strip), with `reader_note`. A "check-place" item has `before`, `words`, `after`, `read`, and the stretch was to run from the first word of `before` to the last word of `after`. A "check-passage" item has `print`, `start`, `end` and `draft`, and the copy was to run over the whole passage. Compare the copy with the image, letter by letter. Do not trust the copy or the 1806 text: the first reader may have copied the 1806 words where the print has others.

## How to copy

- Letters and spelling exactly as printed: "antient", "cloathing", "connexion". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters. A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Punctuation as printed, but it is not checked. Italics are not marked. Footnote marks, running heads, page numbers and catchwords are left out.

## Output

Write one JSON file to the output path, with the Write tool, once. One entry for each place of a "find" item and one for each other item:

{"checks": [{"key": "q0042", "verdict": "found", "reads1771": "", "reads1773": "", "note": ""}]}

- `verdict`:
  - for "find" and "find73": "found" (give the stretch in `reads1771` or `reads1773`), "absent" (say in `note` what the print has there), "not on these pages", or "unsure" (say why);
  - for "check-place" and "check-passage": "right" (the copy is right in its words and letters), "corrected" (give the whole stretch or passage as printed in `reads1771`, and in `reads1773` where that copy was wrong), or "unsure" (say why).
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> entries, <n> found or right, <n> corrected, <n> absent, <n> not on these pages, <n> unsure".
