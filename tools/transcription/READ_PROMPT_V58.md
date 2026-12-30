# Reading places in Vattel's Droit des gens, Londres 1758

Vattel's *Le droit des gens* was first printed in 1758 ("A Londres", in fact Neuchâtel, 2 vols in 4°). A second edition followed at Neuchâtel in 1773. The edition's text is that of 1773. At each place below, machine readings of the 1758 print disagree with each other or with 1773. You read what 1758 prints. The book is in French, with some Latin.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` (the text or a footnote) and:
- `image`: crops of the 1758 lines at the place, under red labels. The crops come from two photographs of the same 1758 page ("first scan", "second scan"). They show the same print: use the first, and the second where the first is faint or cut. A place that runs over a page has a crop for each page.
- `before`, `words`, `after`: the 1773 text at the place. `words` may be empty: 1758 may have a word more there.

## Task

Open the image with the Read tool. Find `before` and `after` in the 1758 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1758 prints it.

- Letters and spelling exactly as printed: "connoître", "sçavoir", "loix", "tems". Never modernize. Never correct a misprint. Never copy the 1773 words where 1758 prints others.
- Long s as s. Ligatures as plain letters ("ae" for æ, "oe" for œ). "&" as "&". Accents and capitals as printed; they are not checked.
- Punctuation as printed. It is not checked. Italics are not marked.
- A word divided at a line end: write it whole and put | where the line ends ("pré-|tendu"). Keep the hyphen if one is printed.
- Leave out the note calls in the text ("(a)", "(*)"), the side notes and § numbers in the margin, running heads, page numbers, signatures and catchwords.
- 1758 may have more words, fewer words, other words or another order: copy what it prints, as far as the last word of `after`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "r000", "reads": "ne fait pas moins de tort à cette Nation que", "same": "no", "note": ""}]}

- `reads`: the 1758 stretch.
- `same`: "yes" if 1758 has exactly the words of `before` + `words` + `after` (spelling of the period, accents, capitals, punctuation and | aside), "no" if a word differs, is more or is missing, "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> same, <n> differ, <n> unsure".
