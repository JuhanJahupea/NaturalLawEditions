# Reading places in Vattel's Essai, Paris 1863

Vattel's *Essai sur le fondement du droit naturel* and his *Dissertation* were first printed in 1747. Pradier-Fodéré reprinted them in 1863, at the head of Vattel's *Le droit des gens* (Paris: Guillaumin, t. I). The edition's text is that of 1747. At each place below, machine readings of the 1863 print disagree with each other or with 1747. You read what 1863 prints. The book is in French, with some Latin.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` (the text or a footnote) and:
- `image`: crops of the 1863 lines at the place, under red labels. The crops come from two photographs of the same 1863 page ("first scan", "second scan"). They show the same print: use the first, and the second where the first is faint or cut. A place that runs over a page has a crop for each page.
- `before`, `words`, `after`: the 1747 text at the place. `words` may be empty: 1863 may have a word more there.

## Task

Open the image with the Read tool. Find `before` and `after` in the 1863 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1863 prints it.

- 1863 modernizes the spelling of 1747 ("lois" for "loix", "était" for "étoit", "et" for "&"). Copy the 1863 spelling. Never copy the 1747 words where 1863 prints others. Never correct a misprint.
- Ligatures as plain letters ("oe" for œ). Accents and capitals as printed; they are not checked.
- Punctuation as printed. It is not checked. Italics are not marked.
- A word divided at a line end: write it whole and put | where the line ends ("pré-|tendu"). Keep the hyphen if one is printed.
- Paragraph numbers ("XXVIII.") and references in the text ("(§ III)") as printed. A note call (a small raised figure) as [1], [2].
- Leave out running heads and page numbers.
- 1863 may have more words, fewer words, other words or another order: copy what it prints, as far as the last word of `after`. If `before` or `after` is not printed, copy the lines between the nearest words you can match, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "r000", "reads": "ordinaire, parce qu'elles ont toutes trois le même objet : savoir, de régler", "same": "no", "note": ""}]}

- `reads`: the 1863 stretch.
- `same`: "yes" if 1863 has exactly the words of `before` + `words` + `after` (spelling, accents, capitals, punctuation and | aside), "no" if a word differs, is more or is missing, "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> same, <n> differ, <n> unsure".
