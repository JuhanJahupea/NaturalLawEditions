# Checking readings of Grotius, *De iure belli ac pacis*: Amsterdam 1631, 1632 and 1646

Grotius's *De iure belli ac pacis* was printed at Amsterdam in 1631, in 1632 and by Blaeu in 1646. The edition's text is that of 1646. A first reader copied a stretch of each print at each place below. You check the three copies on the image and correct them where they are wrong.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit` (the chapter and section);
- `image`: crops of the lines in each print, under red labels "1646", "1631" and "1632" (one may be missing; "(next page)" continues the print above it);
- `pages` (some items): whole pages of a print, where the crop did not show the place. The file name says the print and the leaf ("r0027_1631_n48.jpg": 1631, leaf 48; the next file is the next page). Find the place there;
- `before`, `words`, `after`: the 1646 text as the edition has it (`words` may be empty: 1631 or 1632 may have words more there);
- `reading1646`, `reading1631`, `reading1632`: the first reader's copies, from the first word of `before` to the last word of `after` ("" where the reader had none), and `reader_note`.

## Task

Open the image (and the pages, if any) with the Read tool. Find the stretch in the lines of each print and compare it with the reading, letter by letter, above all at `words`.

- Letters and spelling exactly as printed. Never modernize. Never correct a misprint.
- Long s as s. æ and œ as printed. The ligatures ct, st, ff as plain letters. u and v, i and j, accents, & as printed. The stroke over a vowel for m or n as a tilde ("eorũ"); "q;" for -que.
- A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Punctuation is not checked. Marks of notes (*, a, b) and notes in the margin are left out.
- Do not trust the readings or the 1646 text. The first reader may have copied the edition's words where a print has others, or misread a worn letter. The edition's 1646 text may itself be wrong: say what the 1646 print has.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "r0012", "verdict1646": "right", "reads1646": "", "verdict1631": "corrected", "reads1631": "the whole stretch as 1631 prints it", "verdict1632": "right", "reads1632": "", "note": ""}]}

- `verdict1646`, `verdict1631`, `verdict1632`: "right", "corrected" (give the whole stretch as that print has it in `reads1646`, `reads1631` or `reads1632`), "absent" (the print has nothing at this place: say in `note` what it has around it), "unsure" (say why in `note`), or "none" (the print is not in the images).
- Where a reading is "" and you find the stretch, give it with "corrected".
- `reads...`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> unsure".
