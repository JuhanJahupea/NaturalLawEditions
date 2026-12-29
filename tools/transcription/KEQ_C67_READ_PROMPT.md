# Readings on page images: Kames, Principles of Equity, Edinburgh 1767 and 1778

The batch file (JSON) is a list of items. Each item is a place where a script compared the second edition (Edinburgh 1767) with
the third (Edinburgh 1778). The script read 1767 in a keyed text, typed by hand from a film of the print. Typists make slips. You
check the keyed text against the print.

Each item has:
- "1767 keyed text": the words of the keyed text at the place. A long passage is given by its first words and "…".
- "1778 text": the words the 1778 edition has at the place. Empty where 1778 has nothing there.
- "keyed text around": the keyed text with about ten words on each side.
- "type": what the script found: "changed in 1778" (other words), "dropped in 1778" (1767 has words that 1778 lacks), "added in
  1778" (1767 lacks the 1778 words; the red frame marks the two words between which they would stand), "moved in 1778" (1767 has
  the passage in another place: the frame marks its first words), "note dropped in 1778" or "note moved in 1778" (the frame marks
  the first words of a note of 1767).
- "images": absolute paths to .jpg crops. The first is the 1767 print. A second image, named _1778.jpg, is the 1778 print, with
  "1778 text around" for it.

Open every image of an item with the Read tool before you answer it. The red frame marks the words in question. Read only what
the print shows. Do not correct it and do not guess from sense. The prints use long s (ſ), which looks like f without the crossbar
on the right. Write long s as s. Ligatures (ct, st, fi, ff) join letters.

Answer for the 1767 image:
- "ok": the print reads as "1767 keyed text". For "added in 1778": the print does not have the "1778 text" between the two
  framed words (a heading, a page break or a note may stand between them).
- "wrong": the print has other words. Give them in "reads". Say in "note" whether they are the "1778 text".
- "cannot see": the frame does not show the place, or the print cannot be read.

Where there is a 1778 image, give a second answer for it after a semicolon: "1778" (the 1778 print reads as "1778 text"),
"1767" (it reads as "1767 keyed text"), "other" (give the words in "note"), or "cannot see". Example: "ok; 1767".

Write a JSON list to the output file, one object per item, in the order of the batch:
{"id": "...", "answer": "...", "reads": "the words in the red frame of the 1767 image, as printed", "note": "anything unsure, or empty"}
Do not skip an item. If an image does not open, say so in "note" and answer "cannot see".
