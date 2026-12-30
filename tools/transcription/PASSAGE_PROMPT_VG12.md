# Reading whole pages of Mackintosh's Vindiciae Gallicae, 1st and 2nd editions

Mackintosh's *Vindiciae Gallicae* was printed in London in April 1791 (1st edition), July 1791 (2nd edition, corrected) and August 1791 (3rd edition, with additions). The edition's text is that of the 3rd. The 1st and the 2nd are printed page for page with the 3rd, but the 3rd adds passages and notes. Below are passages of the 3rd that the OCR of the 1st or the 2nd does not find, and some pages read whole. You say what the 1st and the 2nd print.

## Input

A JSON file with `items`. Each item has `key`, `task`, `passage` (the 3rd edition's text; a long passage is cut with […]), `pages1st` and `pages2nd` (images of whole pages of each print; one list may be empty), and for some items `where`, `base_pages` (the 3rd's page numbers), `before` and `after` (the 3rd's words just before and after a passage of the text).

## Task

Open each page image with the Read tool.

- `task` "passage": is the passage printed in that print, on these pages? A footnote is at the foot of the page, under a short rule. Answer "yes" (it is there, with the same words as far as you can see), "differs" (it is there, with other words: copy the whole passage as that print has it), or "no" (it is not there: say in `note` what the print has in its place, for a paragraph the words that join `before` and `after`).
- `task` "title": copy the whole title page of each print, line by line, with | between lines.
- `task` "advertisement": copy the whole advertisement of each print, with its place and date, and on the next page anything printed there (an errata list: copy each entry as printed, with | between entries). Say if the next page is blank.
- `task` "end": copy each print from the first words of `passage` to its last printed word (FINIS included), with | at each page break. Say what follows on the next pages (blank, advertisements of books, another section).

Rules for copying: letters and spelling exactly as printed; never modernize, never correct a misprint. Long s as s; ligatures as plain letters ("ae" for æ). A word divided at a line end: write it whole. Italics and footnote marks are not marked. Give [?] for a letter you cannot read.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"passages": [{"key": "pS4.14.n1", "in1st": "no", "reads1st": "", "in2nd": "", "reads2nd": "", "note": "the 1st prints only the first note on p. 227"}]}

- `in1st`, `in2nd`: for "passage": "yes", "differs", "no" or "unsure"; "" where that print has no pages in the item. For the other tasks: "read", or "unsure".
- `reads1st`, `reads2nd`: the copy (for "passage" only with "differs"); else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> not in the 1st, <n> not in the 2nd, <n> unsure".
