# Reading places in the Meditations of Marcus Aurelius, Glasgow 1742

Hutcheson and Moor's translation of the *Meditations* of Marcus Aurelius Antoninus was printed in Glasgow in 1742. The edition's text is a modern transcription of that print. At each place below the OCR of the 1742 print disagrees with the transcription. You read what 1742 prints. The images are of 1742 only.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` ("text" or "note"), `image`, `before`, `words` and `after`.

- `image`: a crop of the 1742 lines at the place, under a red label.
- `before`, `words`, `after`: the transcription at the place. `words` may be empty: 1742 may have words more there.
- `where` "note": the place is in a footnote at the foot of the page.

## Task

Open the image with the Read tool. Find `before` and `after` in the 1742 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1742 prints it.

- Letters and spelling exactly as printed ("antient", "chuse", "compleat"). Never modernize. Never correct a misprint.
- Capitals as printed; small capitals as capitals.
- Punctuation exactly as printed: commas, semicolons, colons, full stops, question marks, apostrophes, brackets. Quotation marks repeated at the start of each line are typography: leave them out.
- Long s as s. Ligatures as plain letters ("ae" for æ). Italics are not marked.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed.
- Footnote marks (*, †, ‡) after a word: leave them out. Running heads, catchwords, page numbers and signatures are not part of the stretch.
- If 1742 differs by more words, copy what it prints as far as the last word of `after`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "a005", "reads": "the whole stretch as 1742 prints it", "same": "yes", "note": ""}]}

- `reads`: the stretch as 1742 prints it.
- `same`: "yes" if 1742 has exactly the words and letters of `before` + `words` + `after` (punctuation, capitals, | aside); "no" if it differs in any word or letter; "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
