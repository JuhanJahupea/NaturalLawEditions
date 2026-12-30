# Reading places in Hutcheson's Essay on the Passions, London 1742

Hutcheson's *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* was printed in London in 1728. The third edition, London 1742, is revised. The edition's text is that of 1728. At each place below you read what 1742 prints. The images are of 1742 only.

## Input

A JSON file with `items`. Each item has `key`, `unit` and `where`, and one or both of:
- `image`: a crop of the lines of 1742 at the place, under a red label;
- `pages`: whole pages of 1742. Use them where the crop does not show the place, and for the kinds of item below that have no crop.

Most items (`where` is "text" or "note") have `before`, `words`, `after`: the 1728 text at the place. `words` may be empty: 1742 may have words more there, or a new paragraph.

## Task for "text" and "note"

Open the image with the Read tool. Find `before` and `after` in the 1742 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1742 prints it.

- Letters and spelling exactly as printed ("chuse", "compleat", "Ballance"). Never modernize. Never correct a misprint.
- Punctuation exactly as printed: commas, semicolons, colons, full stops, question marks, brackets, quotation marks, apostrophes. Look closely: the punctuation is checked.
- Long s as s. Ligatures as plain letters ("ae" for æ). Capitals as printed; small capitals as capitals. Italics are not marked.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed.
- A new paragraph inside the stretch: put ¶ where it begins.
- Footnote marks (*, †) after a word: leave them out. Running heads, catchwords, page numbers and marginal titles are not part of the stretch.
- 1742 may differ by many words, or say the same thing in other words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where 1742 agrees with the 1728 words again, and say so in `note`.
- If the place is not in the images, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Other kinds of item

- `where` "footnote": `note1742` is a footnote that 1742 is said to add. Find it at the foot of the page and copy the whole footnote as printed, with its mark. If 1742 has no such footnote, give "" and say so in `note`.
- `where` "margin": `first` gives the first words of a paragraph, `margin1728` the marginal titles of 1728 beside it (titles separated by ·). Copy the marginal titles 1742 prints beside that paragraph, separated by " · ". Give "" if there are none.
- `where` "heading": copy the section heading 1742 prints at the start of the section (`title1728` is that of 1728), without "SECT." and the number.
- `where` "title page": copy the whole title page, the lines separated by " / ". `text1728` is the title page of 1728.
- `where` "contents": copy the whole table of contents (all pages given), without the page numbers. Put " / " between entries. `text1728` is that of 1728.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "tn005", "reads": "the whole stretch as 1742 prints it", "same": "no", "note": ""}]}

- `reads`: the stretch as 1742 prints it (or the footnote, margin, heading, title page, contents).
- `same`: "yes" if 1742 has exactly the words, letters and punctuation of `before` + `words` + `after` (or of `note1742`, `margin1728`, `title1728`, `text1728`), | and ¶ aside; "no" if it differs in any of them; "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
