# Reading places in Grotius, *De iure belli ac pacis*: Amsterdam 1631, 1632 and 1646

Grotius's *De iure belli ac pacis* was printed at Amsterdam in 1631 and again in 1632, both revised by the author, and by Blaeu in 1646. The edition's text is that of 1646. At each place below, an OCR of 1631 or of 1632 reads something else. The OCR is often wrong. You read what each print has.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit` (the chapter and section);
- `image`: crops of the lines in each print, under red labels "1646", "1631" and "1632". One may be missing. A label with "(next page)" continues the print above it on the next page.
- `before`, `words`, `after`: the 1646 text at the place, as the edition has it. `words` may be empty (1631 or 1632 may have words more there).

## Task

Open the image with the Read tool. For each print in the image, find `before` and `after` in its lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as that print has it.

- Letters and spelling exactly as printed. Never modernize. Never correct a misprint.
- Long s as s. Write æ and œ as printed (æ, œ). The ligatures ct, st, ff as plain letters. u and v, i and j as printed. Accents (à, hîc, ô) as printed. & as &.
- Marks of abbreviation as printed: the stroke over a vowel for m or n as a tilde ("eorũ", "quã"); "q;" for -que.
- A word divided at a line end: write it whole and put | where the line ends ("occi-|dantur"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Marks of notes (*, a, b) and notes or references printed in the margin beside the lines: leave them out.
- The print may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `before` or `after` is not there, start or stop where the print's words agree with the 1646 text again, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "r0012", "reads1646": "probare videtur, Quæst. LXXXIV in Exodum", "same1646": "yes", "reads1631": "probare videtur, Quæst. LXXXIV in Exodum", "same1631": "yes", "reads1632": "probare videtur, Quæst. LXXXIV in Exodum", "same1632": "yes", "note": ""}]}

- `reads1646`, `reads1631`, `reads1632`: the stretch as each print has it; "" where that print is not in the image.
- `same1646`, `same1631`, `same1632`: "yes" if the print has exactly the words and letters of `before` + `words` + `after` (punctuation, |, long s and the marks of notes aside), "no" if it differs, "unsure" if you cannot tell, "" if the print is not in the image.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, 1646 <n> differ, 1631 <n> differ, 1632 <n> differ, <n> unsure".
