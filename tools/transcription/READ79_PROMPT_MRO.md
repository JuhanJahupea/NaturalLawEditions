# Reading places in Millar's Ranks, London 1779

Millar's *Origin of the Distinction of Ranks* was printed in London in 1779 (the third edition) and again in Edinburgh in 1806. The edition's text is that of 1806. At each place below, the OCR of the 1779 print reads something else. The OCR is often wrong. You read what 1779 prints.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text or a footnote);
- `image`: a crop with red labels. "1779" is the print you read. "1781" is a reissue of the same printing (the same type, another copy): use it where 1779 is faint or cut. Some images also have "1806": the 1806 print.
- `pages` (some items only): images of whole pages of 1779 (or 1781). Where the crops do not show the place, open them and find it there.
- `before`, `words`, `after`: the 1806 text at the place. `words` may be empty (1779 may have a word more there).

## Task

Open the image with the Read tool. Find `before` and `after` in the 1779 lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1779 prints it.

- Letters and spelling exactly as printed: "superiour", "cloathing", "connexion", "untill". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff) as plain letters. Keep apostrophes and hyphens inside a line as printed.
- A word divided at a line end: write it whole and put | where the line ends ("pre-|eminence", "superi|our"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked.
- Footnote marks (*, †, ‡) after a word: leave them out.
- If the stretch is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

If the image has a "1806" crop, copy the same stretch from it too.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "r001", "reads": "at the same time it is evident", "same": "no", "reads1806": "", "note": ""}]}

- `reads`: the 1779 stretch.
- `same`: "yes" if 1779 has exactly the words and letters of `before` + `words` + `after` (punctuation and | aside), "no" if it differs, "unsure" if you cannot tell.
- `reads1806`: only where the image has a "1806" crop; else "".
- `note`: short, or "". Say "1779 faint, read from 1781" where you used 1781.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> same, <n> differ, <n> unsure".
