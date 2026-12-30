# Reading De Lolme's *Constitution of England*, London 1775

De Lolme's *Constitution of England* was printed in English in London in 1775, and again in 1777, 1781 and 1784. The edition's text is that of 1784. You read what the edition of 1775 prints. The images are page scans of two copies of the same 1775 printing: "1775 film" (a microfilm, often faint) and "1775 Google" (often clearer). Both copies have the same words; use whichever is clearer.

## Input

A JSON file with `items`. Each item has a `key` and a `kind`.

**kind "place"**: one place where the OCR of 1775 reads something other than the 1784 text. The OCR is often wrong.
- `unit`, `where` (the text or a footnote);
- `image`: a crop of the lines of both copies, under red labels; or `images`: whole pages of 1775 where the place stands (find it there; a footnote is at the foot of the page);
- `before`, `words`, `after`: the 1784 text at the place. `words` may be empty (1775 may have words more there).

**kind "passage"**: lines of 1775 that the script could not match with the 1784 text (1784 may drop them, or reword them).
- `images`: crops of the lines, one image a page and copy;
- `start`, `end`: the OCR's words at the start and the end of the stretch (often garbled);
- `before1784`, `after1784`: the 1784 text before and after the place, for orientation.

**kind "note"**: a footnote of 1784 that the script did not find in 1775.
- `images`: whole pages of 1775 where the paragraph of the note stands (the footnotes are at the foot of the page);
- `note1784`: the note in 1784; `text1784`: the start of its paragraph in 1784.

**kind "page"**: whole pages to transcribe (`images`, `what`).

## Task

Open every image of the item with the Read tool.

- **place**: find `before` and `after` in the lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1775 prints it. 1775 may differ by many words or say the same thing in other words: copy what it prints, as far as the last word of `after`. If the first words of `before` or the last words of `after` are not in 1775, start or stop where the words of 1775 agree with the 1784 text again, and say so in `note`.
- **passage**: transcribe the lines from the words that `start` stands for to the words that `end` stands for. If the stretch is a footnote, copy the footnote only; if it is main text, copy the main text only. Leave out running heads, page numbers, catchwords and signatures (the letter and figure at the foot of some pages, "H 2"). Begin the copy with "NOTE: " where the stretch is a footnote.
- **note**: look for the footnote on the pages. Say whether 1775 prints it, and copy it as 1775 prints it (it may be worded differently). If 1775 prints a different footnote at that place, copy that one and say so in `note`.
- **page**: transcribe each page, the two copies once (they are the same pages). Put " / " between the lines of a title page; mark each page with "[leaf N]".

How to copy:
- Letters and spelling exactly as printed: "compleat", "intirely", "dependant", "publick". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff, ae, oe) as plain letters. Keep apostrophes and hyphens inside a line as printed.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence"). Keep the hyphen if one is printed. In passages, notes and pages, put | at every line end.
- Punctuation as printed, but it is not checked. Italics and small capitals are not marked. Footnote marks ("(a)", "*") after a word: leave them out.
- A word you cannot read: give what you can, with [?] for each unreadable letter, and say so in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "p0012", "reads1775": "the same time it is evident", "same": "no", "present": "", "note": ""}]}

- `reads1775`: the copy (for "page", all pages in one string).
- `same` (places only): "yes" if 1775 has exactly the words and letters of `before` + `words` + `after` (punctuation and | aside), "no" if it differs, "unsure" if you cannot tell. "" for the other kinds.
- `present` (notes only): "yes", "no" or "unsure". "" for the other kinds.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
