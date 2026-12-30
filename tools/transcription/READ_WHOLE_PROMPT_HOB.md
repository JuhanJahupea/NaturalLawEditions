# Reading a whole page of the 1651 print against the keyed text (Hobbes, *Leviathan*, London 1651)

The edition's text is the first edition of Leviathan (London 1651) as the Text Creation Partnership keyed it (EEBO-TCP). Your task file names one part of the book: the folded table of the sciences in chapter 9, the contents, or the engraved title page. It gives the page images (two copies, and for the table also the halves of each image) and the keyed text, one line per entry. You read the print and write the text of that part as printed.

## What to write

- One line per entry of the print, in the print's order: for the contents, one line per heading or chapter, as "Chap. 5. Of Reason and Science. Page. 18"; for the engraved title page, one line per group of engraved words, from the top; for the table, one line per box of the table, top to bottom and left to right, each line beginning with its depth in the table as a number and a tab (0 for "SCIENCE", 1 for the two boxes it divides into, and so on), the box's words after it.
- The contents run over two pages: put a line `[page]` where the second page begins.
- Transcribe letter by letter: long s as s; keep the ligatures æ and œ, the spelling, capitals, u and v, i and j, and the stops. Do not correct the print.
- The keyed text has slips: words the keyers cut short ("ARITHMETI QU"), boxes they keyed twice or in the wrong place, letters they could not read (◊). Give the print, not the keyed text. Leave out rows of dots and braces; keep a word the dots lead to in its box.
- Where you cannot read a word in either copy, write it as far as you can read it and add ` [?]`.

## Output

Write one JSON file with the Write tool, at the output path given:

```
{"task": "T2", "lines": ["The Contents of the Chapters.", "The first part, Of MAN.", "Chap. Introduction. Page. 1", "..."],
 "differences": ["the keyed text has 'Page. 4' for chapter 2; the print has 'Page. 4'"], "sure": true, "note": ""}
```

- `lines`: the text as printed, one string per line (for the table, "<depth>\t<words>").
- `differences`: each place where the print differs from the keyed text, in a short sentence.
- `sure`: false if some of the print is unreadable in both copies; say where in `note`.

Read the task file and the images with the Read tool. Do not run scripts or shell commands and do not open other files. When done, reply with one line: the task, the number of lines, the number of differences.
