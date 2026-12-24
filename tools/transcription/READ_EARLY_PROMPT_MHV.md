# Reading places in Millar's Historical View, London 1787 and London 1790

Millar's *Historical View of the English Government* was printed in London in 1787, again in 1790, and in London in 1803. The edition's text is that of 1803. At each place below, the OCR of 1787 or of 1790 reads something else. The OCR is often wrong. You read what 1787 and 1790 print.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text or a footnote);
- `image`: a crop with red labels "1787" and "1790" (one of them may be missing). Some images also have "1803".
- `pages` (some items only): images of whole pages of 1787 and 1790. Where the crops do not show the place, open them and find it there (a footnote is at the foot of the page).
- `before`, `words`, `after`: the 1803 text at the place. `words` may be empty (1787 or 1790 may have words more there).

## Task

Open the image with the Read tool. For each print in the image, find `before` and `after` in its lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as that print has it.

- Letters and spelling exactly as printed: "connexion", "enterprize", "houshold", "langour". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff, ae, oe) as plain letters: "ae" for æ. Keep apostrophes and hyphens inside a line as printed.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Footnote marks (*, †, a, b) after a word: leave them out.
- The print may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where the print's words agree with the 1803 text again, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

If the image has a "1803" crop, copy the same stretch from it too.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "h0012", "reads1787": "the same time it is evident", "same1787": "no", "reads1790": "the same time it is evident", "same1790": "no", "reads1803": "", "note": ""}]}

- `reads1787`, `reads1790`: the stretch as each print has it; "" where that print is not in the image.
- `same1787`, `same1790`: "yes" if the print has exactly the words and letters of `before` + `words` + `after` (punctuation and | aside), "no" if it differs, "unsure" if you cannot tell, "" if the print is not in the image.
- `reads1803`: only where the image has a "1803" crop; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, 1787 <n> differ, 1790 <n> differ, <n> unsure".
