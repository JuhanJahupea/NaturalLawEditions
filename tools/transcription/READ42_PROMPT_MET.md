# Reading places in Hutcheson's Metaphysicae synopsis, Glasgow 1742

Hutcheson's *Metaphysicae synopsis* was printed in Glasgow in 1742. The second edition, Glasgow 1744 (*Synopsis metaphysicae*, "editio altera auctior"), is revised and enlarged. The edition's text is that of 1744. The book is in Latin. At each place below you read what 1742 prints. The images are of 1742 only.

## Input

A JSON file with `items`. Each item has `key`, `unit` and `where`, and one or more images:
- `image`: a crop of the lines of 1742 at the place, under a red label with the 1742 page;
- `image2` ("order" items only): a second crop;
- `pages` (title page only): the whole page.

Most items (`where` is "text") have `before`, `words`, `after`: the 1744 text at the place. `words` may be empty: 1742 may have words more there. `words` may be shortened as "first words … [N words] … last words": a long 1744 passage, which 1742 may not have at all. " ¶ " in the 1744 text marks the start of a new section. Some items have `ocr`: a rough machine reading of words that 1742 has at the place and 1744 lacks. It is often wrong; use it only to find the lines.

## Task for "text"

Open the image with the Read tool. Find `before` and `after` in the 1742 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1742 prints it.

- Letters and spelling exactly as printed. Never correct a misprint. Never copy the 1744 words where 1742 prints others.
- Long s as s. Ligatures as plain letters ("ae" for æ, "oe" for œ, "ct" and "st" as two letters). "&" as "&". Accents as printed (they are not checked).
- Capitals as printed; small capitals as capitals. Italics are not marked.
- Punctuation as printed. It is not checked.
- A word divided at a line end: write it whole and put | where the line ends ("cer-|tissimum"). Keep the hyphen if one is printed.
- Side notes in the margin, running heads, page numbers and catchwords are not part of the stretch.
- 1742 may differ by many words, or say the same thing in other words, or have the words in another order: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where 1742 agrees with the 1744 words again, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Task for "order"

The 1742 text runs differently here: the words before and after the place may stand on different pages of 1742.
- `image` shows the 1742 lines where `before` stands. Copy from the first word of `before` to the end of that sentence in 1742 (the next full stop, colon or question mark), into `reads`.
- `image2` shows the 1742 lines where `after` stands. Copy from the start of the sentence that holds the first words of `after` to the last word of `after`, into `reads2`.
- If an image is missing or the words are not in it, give "" and say so in `note`.

## Task for "title page"

Copy the whole title page, the lines separated by " / ". `text1744` is the title page of 1744.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "r005", "reads": "the whole stretch as 1742 prints it", "reads2": "", "same": "no", "note": ""}]}

- `reads`: the stretch as 1742 prints it (or the title page).
- `reads2`: only for "order" items; else "".
- `same`: "yes" if 1742 has exactly the words and letters of `before` + `words` + `after` (punctuation, accents, capitals, | aside; long s as s; "&" and "et" count as one word); "no" if it differs in any word or letter; "unsure" if you cannot tell. For "order" items and the title page, "no".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
