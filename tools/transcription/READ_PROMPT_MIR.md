# Reading places in Turnbull's Philosophical Enquiry, London 1731

George Turnbull's *Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ* was printed in London in 1731, and again, revised, in 1732 and 1739. The edition's text is that of 1739. At each place below, the OCR of 1731 reads something else. The OCR is often wrong. You read what 1731 prints.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`;
- `image`: a crop of the 1731 page, with a red label "1731 p. N". Some crops have two parts (the place runs over a page turn); read them in order.
- `before`, `words`, `after`: the 1739 text at the place. `words` may be empty (1731 may have words more there).

Items that name the same image follow each other: open it once.

## Task

Open the image with the Read tool. Find `before` and `after` in its lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1731 prints it.

- Letters and spelling exactly as printed: "connexion", "spight", "publick". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff, ae, oe) as plain letters. Keep apostrophes and hyphens inside a line as printed.
- Words in capitals or small capitals (GOD, SAVIOUR, JESUS CHRIST): write them in capitals.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|tension"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Footnote marks (*, †, ||) after a word: leave them out. Skip the page number, the catchword and any footnote that stands between the lines of the stretch.
- 1731 may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where the 1731 words agree with the 1739 text again, and say so in `note`. If `after` is empty, the place ends a paragraph: copy to the end of the 1731 paragraph (it may end earlier or later).
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "m001", "reads1731": "And if the Christian religion|is the best publick one that", "same1731": "yes", "note": ""}]}

- `reads1731`: the stretch as 1731 prints it; "" if the place is not in the image.
- `same1731`: "yes" if 1731 has exactly the words and letters of `before` + `words` + `after` (punctuation, capitals and | aside), "no" if it differs, "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
