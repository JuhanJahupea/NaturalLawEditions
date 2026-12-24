# Marks of doubt in Grotius, *De iure belli ac pacis* (Amsterdam: Blaeu 1646), read on crops

The page files of this book were transcribed from the scan. In some lines the readers left marks of doubt: "[?]" one letter not read, "[...]" words not read, "[word?]" a guess, "[Hebrew]" a Hebrew word not transcribed. You read each line again on a sharper image and give the line as the print has it.

## Input

Your batch file holds items. Each item has:
- IMAGE: one image. It shows the line across the page with the line above and below, then the line again in two overlapping halves (left, right) at twice the size. A margin note: its lines and then the margin at twice the size. Open the image with the Read tool.
- LINE: the line of the page file as a JSON string; NOTE: a margin note as a JSON string ("\n" between its lines). ABOVE, BELOW, BESIDE: context only. GLOSS: the edition's English of Greek on the line, if any.

## Rules

- Write what the print has, letter by letter: spelling, accents, punctuation, the long s "ſ", "q;" for the -que sign, the tilde over a vowel for m or n, "ꝰ" for -us, the line-end hyphen. A misprint stays as printed.
- Keep the markup <i>…</i> and everything the image confirms. Change only what the image shows is wrong.
- Replace a mark by the reading where the image shows it. Keep "[?]" for a letter, or "[...]" for words, that the image does not show (ink lost, blot, cut off). Do not guess.
- Hebrew: the letters as printed, in reading order (right to left as Unicode stores it), with points only where the print has them. Greek: letters, accents and breathings as printed, no <i>.

## Output

Write one JSON file to the output path with the Write tool, once, at the end:

{"items": [{"id": "D001", "text": "<the whole line (or margin note) as printed>", "status": "read", "remark": ""}]}

- status: "read" (every mark resolved), "partly" (some marks remain), "unread" (no mark could be resolved; text unchanged), "blot" (the mark stands for a blot or damage in this copy, and the print cannot be read there).
- remark: short, or "" (for example "the letter is a u turned").

Do every item in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<batch>: <n> items, <n> read, <n> partly, <n> unread or blot".
