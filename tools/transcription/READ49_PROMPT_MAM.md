# Reading places in the Meditations of Marcus Aurelius, Glasgow 1749

Hutcheson and Moor's translation of the *Meditations* of Marcus Aurelius Antoninus was printed in Glasgow in 1742. The second edition, Glasgow 1749 (two volumes), is revised. The edition's text is that of 1742. At each place below you read what 1749 prints. The images are of 1749 only.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` ("text" or "note"), `image`, `before`, `words` and `after`.

- `image`: crops of the 1749 lines at the place, under red labels. Most images show the same lines twice, from two copies of 1749: the film and a Google copy. They are the same setting of type. Use the clearer one; where one is blurred or stained, read the other. The lines may run over a page break: then the crops of one copy follow each other, one for each page. A few images are a whole page, or two pages ("the whole page" in the label): find the place on it.
- `before`, `words`, `after`: the 1742 text at the place. `words` may be empty: 1749 may have words more there. `before` or `after` may be empty at the start or end of a paragraph or note.
- `where` "note": the place is in a footnote. The 1749 footnotes are set in two columns at the foot of the page: read down the left column, then the right.

## Task

Open the image with the Read tool. Find `before` and `after` in the 1749 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1749 prints it.

- Letters and spelling exactly as printed ("antient", "chuse", "intire"). Never modernize. Never correct a misprint.
- Capitals as printed: 1749 often has a small letter after a full stop. Small capitals as capitals.
- Punctuation exactly as printed: commas, semicolons, colons, full stops, question marks, apostrophes, brackets. Quotation marks repeated at the start of each line are typography: leave them out.
- Long s as s. Ligatures as plain letters ("ae" for æ). Italics are not marked.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed.
- Footnote marks (*, †, ‡) after a word: leave them out. Running heads, catchwords, page numbers and signatures are not part of the stretch.
- 1749 may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where 1749 agrees with the 1742 words again, and say so in `note`.
- If `before` and `after` are both empty, copy the whole of `words` as 1749 prints it (a short verse or sentence, or a note).
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "m005", "reads": "the whole stretch as 1749 prints it", "same": "no", "note": ""}]}

- `reads`: the stretch as 1749 prints it.
- `same`: "yes" if 1749 has exactly the words and letters of `before` + `words` + `after` (punctuation, capitals, | aside); "no" if it differs in any word or letter; "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
