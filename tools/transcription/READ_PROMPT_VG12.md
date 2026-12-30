# Reading places in Mackintosh's Vindiciae Gallicae, 1st and 2nd editions

Mackintosh's *Vindiciae Gallicae* was printed in London in April 1791 (1st edition), July 1791 (2nd edition, corrected) and August 1791 (3rd edition, with additions). The edition's text is that of the 3rd. At each place below, the OCR of the 1st or of the 2nd reads something else. The OCR is often wrong. You read what the 1st and the 2nd print.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text or a footnote);
- `image`: a crop with red labels "1st ed." and "2nd ed." (one of them may be missing);
- `pages` (some items only): images of whole pages of a print whose crop is missing. Find the place there (a footnote is at the foot of the page);
- `before`, `words`, `after`: the 3rd edition's text at the place. `words` may be empty (the 1st or the 2nd may have words more there).

## Task

Open the image with the Read tool. For each print in the image, find `before` and `after` in its lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as that print has it.

- Letters and spelling exactly as printed: "honour" or "honor", "encrease", "falshood", "connexion". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff, ae, oe) as plain letters: "ae" for æ. Keep apostrophes and hyphens inside a line as printed.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Footnote marks (*, †) after a word: leave them out.
- The print may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where the print's words agree with the 3rd's again, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "v0012", "reads1st": "the same time it is evident", "same1st": "no", "reads2nd": "the same time it is evident", "same2nd": "no", "note": ""}]}

- `reads1st`, `reads2nd`: the stretch as each print has it; "" where that print is not in the image or the pages.
- `same1st`, `same2nd`: "yes" if the print has exactly the words and letters of `before` + `words` + `after` (punctuation and | aside), "no" if it differs, "unsure" if you cannot tell, "" if the print is not there.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, 1st <n> differ, 2nd <n> differ, <n> unsure".
