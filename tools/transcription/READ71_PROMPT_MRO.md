# Reading places in Millar's Ranks, London 1771 and 1773

Millar's *Observations concerning the Distinction of Ranks in Society* was first printed in London in 1771. A second edition, "greatly enlarged", followed in London in 1773. Millar revised the book again for 1779, and the edition's text is that of 1806. At each place below, 1771 or 1773 may print other words than 1806. The OCR of these films is poor. You read what the print has.

## Input

A JSON file with `items`. Each item has `key`, `kind`, `unit`, `where` (the text or a footnote) and `images`: one or more images with red labels. Open each with the Read tool. "London 1771" is a page, part of a page or a strip of lines of the 1771 print. "London 1773" (some items only) is a strip of the 1773 print. A whole page may come in two parts. The film of 1771 shows the facing page through the paper: read the dark letters, not the faint mirrored ones.

### kind "place"

- `before`, `words`, `after`: the 1806 text at the place. `words` may be empty (the earlier print may have a word or more there).
- `read`: the prints to read, "1771" and sometimes "1773".
- `draft` (some items only): what the OCR of another printing of 1771 (Dublin) has between `before` and `after`. It is often wrong, and London 1771 may differ from it. Use it only to find the place.

Find `before` and `after` in the London 1771 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1771 prints it. 1771 may word the passage otherwise: then copy what stands between the words of `before` and `after` that it has. If 1771 has neither `before` nor `after` there, or the image does not show the place, write "" and say so in `note`. Do the same for "London 1773" where `read` has "1773".

### kind "passage"

- `print`: "1771" or "1773", the print to read.
- `start`, `end`: the first and last words of the passage, from the OCR (they may be misread).
- `draft`: the OCR of the whole passage. It is often wrong.

Find the passage in the images and copy it, from its first word to its last word, exactly as the print has it. It may run over two or more pages: leave out the running heads, page numbers, catchwords and any footnote that stands between (copy a footnote only if the passage is itself a footnote). Use the draft only to find your way. Where the passage runs on beyond the images, copy what they show and say so in `note`.

## How to copy

- Letters and spelling exactly as printed: "antient", "cloathing", "connexion", "untill". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff) as plain letters. Keep apostrophes and hyphens inside a line as printed.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence", "superi|our"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Footnote marks (*, †, ‡, a, b) after a word: leave them out. A running head, a page number or a catchword at the foot of a page: leave it out.
- A word you cannot read: give what you can with [?] for each unreadable letter, and say so in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "q0001", "reads1771": "", "same1771": "", "reads1773": "", "same1773": "", "note": ""}]}

- `reads1771`, `reads1773`: the stretch (or the passage) as that print has it; "" for a print you were not asked to read, or that does not have the place.
- `same1771`, `same1773`, for kind "place" only: "yes" if the print has exactly the words and letters of `before` + `words` + `after` (punctuation, capitals and | aside), "no" if it differs, "unsure" if you cannot tell, "" if not asked. For kind "passage" leave them "".
- `note`: short, or "". Say "not in the images" where the place is not shown.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> same, <n> differ, <n> unsure, <n> not found".
