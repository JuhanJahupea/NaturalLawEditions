# Reading: Pufendorf, Einleitung zu der Historie, Frankfurt 1682, 1683 and 1684

The prints of 1683 and 1684 are new settings of the book of 1682, page for page. They change some words. A script compared the OCR of the three prints and found places where 1683 and 1684 may read otherwise than 1682. You read these places on the images.

Input: a JSON list of places, one per line:
{"id", "image", "before", "text", "after", "ask", "page"}
- image: a .jpg with the same lines in three prints, each strip under a red label: 1682, 1683, 1684. A print can have two strips (a page turn). A strip can be missing.
- before, text, after: the words of 1682 at the place, as transcribed. text is "" where 1683 and 1684 may add words between before and after.
- The transcription writes long s as s, aͤ oͤ uͤ as ä ö ü, the virgule as "/". A tilde marks a left-out n or m ("uñ" und, "dẽ" den or dem, "vō" von).
- ask: "later" or "1682".

Task:
- Find the place in each strip: the words of before, then text, then after. German is in Fraktur; Latin, French and names are often in roman type.
- ask "later": write what 1683 and 1684 print at the place, in place of text.
- ask "1682": write what 1682 prints at the place (the transcription may be wrong there), and also 1683 and 1684.

How to write a reading:
- Letter for letter, as printed: s for long s, ß as ß, ä ö ü for aͤ oͤ uͤ, "/" for the virgule. Keep the print's spelling, abbreviations, capitals and word division. Do not modernise. Do not correct.
- A word divided at a line end: write it whole, without the hyphen.
- Write only the words in place of text: not the words of before or after.
- "" where the print has nothing in place of text (the words are left out).
- null where the strip is missing or cut off, or you cannot find the place in it.

Output: {"places": [{"id", "r82", "r83", "r84", "sure", "note"}]}
- r82: only for ask "1682"; leave it out otherwise.
- sure: false if a letter or a word is hard to read, or the place is hard to find. note: say which, in a few words. Else note "".

Work through every place, in order. Look at each image once. Write the output file once, with the Write tool. Do not run scripts or shell commands, and do not open other files. When done, reply with one line: places read, places not sure.
