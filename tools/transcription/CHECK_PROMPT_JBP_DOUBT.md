# Checking readings of marks of doubt in Grotius, *De iure belli ac pacis* (Amsterdam: Blaeu 1646)

The page files of this book were transcribed from the scan. In some lines the transcribers left marks of doubt: "[?]" one letter not read, "[...]" words not read, "[word?]" a guess, "[Hebrew]" a Hebrew word not transcribed. A first reader read each line again on a sharper image. You check the first reading on the same image and correct it where it is wrong.

## Input

Your batch file holds items. Each item has:
- IMAGE: one image. It shows the line across the page with the line above and below, then the line again in two overlapping halves (left, right) at twice the size. A margin note: its lines and then the margin at twice the size. Open the image with the Read tool.
- LINE: the line of the page file, with its marks, as a JSON string; NOTE: a margin note as a JSON string ("\n" between its lines). ABOVE, BELOW, BESIDE: context only. GLOSS: the edition's English of Greek on the line, if any.
- FIRST READING: the first reader's text of the line, its status ("read": every mark resolved; "partly"; "unread"; "blot": the mark stands for a blot or damage in this copy) and remark.

## Rules

- Write what the print has, letter by letter: spelling, accents, punctuation, the long s "ſ", "q;" for the -que sign, the tilde over a vowel for m or n, "ꝰ" for -us, the line-end hyphen. A misprint stays as printed.
- Keep the markup <i>…</i> and everything the image confirms.
- Do not trust the first reading. Above all check each place where the LINE has a mark: is the reading what the print shows, letter by letter? Where the first reader called a mark a blot, look whether the letters can be read after all, from the shapes that remain and the words around them. Keep "[?]" for a letter, or "[...]" for words, that the image does not show. Do not guess.
- Hebrew: the letters as printed, in reading order (right to left as Unicode stores it), with points only where the print has them. Greek: letters, accents and breathings as printed, no <i>.

## Output

Write one JSON file to the output path with the Write tool, once, at the end:

{"items": [{"id": "D001", "verdict": "right", "text": "<the whole line (or margin note) as printed>", "status": "read", "remark": ""}]}

- verdict: "right" (the first reading stands), "corrected" (you changed it), or "unsure" (you cannot tell; say why in remark).
- text: always the whole line as you read it (the first reading's text where it is right).
- status: as in the first reading: "read", "partly", "unread" or "blot".
- remark: short, or "" (with "corrected": what you changed and why).

Do every item in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<batch>: <n> items, <n> right, <n> corrected, <n> unsure".
