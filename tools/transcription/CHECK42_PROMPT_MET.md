# Checking readings of Hutcheson's Metaphysicae synopsis, Glasgow 1742

Hutcheson's *Metaphysicae synopsis* was printed in Glasgow in 1742. The second edition, Glasgow 1744 (*Synopsis metaphysicae*, "editio altera auctior"), is revised and enlarged. The edition's text is that of 1744. The book is in Latin. A first reader copied a stretch of 1742 at each place below. You check the reading on the images and correct it where it is wrong or incomplete. The images are of 1742 only.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` ("text", "order" or "title page"), and:
- `image`: a crop of the lines of 1742 at the place, under a red label with the 1742 page; `image2` ("order" items only): a second crop;
- `pages` (some items): whole pages of 1742. Open them where the crops do not show the whole place. The crops of these items were too small: the first reader could not see all of the stretch.
- `before`, `words`, `after`: the 1744 text at the place. `words` may be empty: 1742 may have words more there. `words` may be shortened as "first words … [N words] … last words": a long 1744 passage, which 1742 may not have at all. " ¶ " marks the start of a new section in 1744. Some items have `ocr`: a rough machine reading of words that 1742 has at the place and 1744 lacks; it is often wrong; use it only to find the lines. The title page item has `text1744`.
- `reading`: the first reader's copy of 1742 from the first word of `before` to the last word of `after` ("" where the reader did not copy it: then find and copy the stretch yourself); `reading2` ("order" items only); `reader_note`.

## Task

Open the images with the Read tool. Find the stretch in the 1742 lines and compare it with `reading`, word by word and letter by letter, above all where it differs from the 1744 words.

- Letters and spelling exactly as printed. Never correct a misprint. Never copy the 1744 words where 1742 prints others.
- Long s as s. Ligatures as plain letters ("ae" for æ, "oe" for œ, "ct" and "st" as two letters). "&" as "&". Accents as printed (they are not checked).
- Capitals as printed; small capitals as capitals. Italics are not marked. Punctuation as printed; it is not checked.
- A word divided at a line end: whole, with | where the line ends ("cer-|tissimum"); keep a printed hyphen.
- Side notes in the margin, running heads, page numbers and catchwords are not part of the stretch. A stretch may run onto the next page: go on there.
- 1742 may differ by many words, say the same thing in other words, or have the words in another order: the stretch is what 1742 prints from the first word of `before` to the last word of `after`. If `before` or `after` is not in 1742, start or stop where 1742 agrees with the 1744 words, and say so in `note`.
- "order" items: the words before and after the place may stand on different pages of 1742. `reading` runs from the first word of `before` to the end of that sentence in 1742; `reading2` from the start of the sentence that holds the first words of `after` to the last word of `after`. Check both on the pages. If 1742 has the 1744 `words` anywhere on the pages given, say where in `note`.
- The title page: the whole page, the lines separated by " / ".
- Do not trust `reading` or the 1744 text.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "r005", "verdict": "right", "reads": "", "reads2": "", "note": ""}]}

- `verdict`: "right" (the reading is complete and right in its words and letters), "corrected" (give the whole stretch as 1742 prints it in `reads`, and for "order" items both `reads` and `reads2`; also where `reading` is ""), "absent" (1742 has neither `before` nor `after` nor the words on the images: say what it has in `note`), or "unsure" (say why in `note`).
- `reads`, `reads2`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> right, <n> corrected, <n> unsure".
