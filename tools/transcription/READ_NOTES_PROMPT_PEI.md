# Reading: side notes of Pufendorf, Einleitung zu der Historie (Frankfurt 1682)

The side notes in the margins of this book are set in narrow lines. Some words are divided at a line end, with or without a hyphen. The transcription keeps a space at some of these places ("deß menſch lichen"). You check each place on the page image.

Input: a JSON list, one place per line:
{"id", "image", "note", "line", "pieces", "page"}
- image: a .jpg of the outer margin of the page and part of the text beside it.
- note: the side note as transcribed, one string per print line (long s as ſ).
- line: the number of the note line (from 1) that ends with the first piece.
- pieces: the last word of that line and the first word of the next line, e.g. ["menſch", "lichen"].

Task: find the note in the margin of the image. Look at the end of the given line and the start of the next.
- divided: true if the two pieces are one word divided at the line end; false if they are two words.
- hyphen: true if the print shows a hyphen (or a double hyphen) after the first piece; false if not.
- print: the two lines as you read them, joined with " | ", letter for letter (long s as ſ).

Output: {"places": [{"id", "divided", "hyphen", "print", "sure", "note"}]}
- sure: false if the line end is hard to see. note: a few words on what is unclear, or "".

Work through every place. Look at each image once. Write the output file once, with the Write tool. Do not run scripts or shell commands, and do not open other files. When done, reply with one line: places read, places not sure.
