# The Greek of Grotius, *De iure belli ac pacis* (Amsterdam: Blaeu 1646), read again on crops

The page files of this book were transcribed from the scan and read a second time. Some Greek is still in doubt: the readers left marks ("[?]" one letter not read, "[...]" words not read, "[word?]" a guess, "[Greek]" a word not transcribed), and the English glosses of some passages say the Greek is corrupt or cut off. You read each place again on sharper images and give the Greek as the print has it.

## Input

Your batch file holds places. Each place has:
- IMAGES: one or more images. Each image shows the place's lines across the page (with the line above and below), then each line again in two overlapping halves (left, right) at twice the size. Open every image with the Read tool.
- GLOSS: the edition's present glosses on this Greek (id, the Greek as the edition reads it, the English, the source, a note). They may rest on a wrong reading.
- LINE scan S line N: the lines of the page file, as JSON strings, to be checked. LINE BEFORE and LINE AFTER are context only; the Latin after the Greek is often Grotius's own version of it.

## Rules

- Write what the print has, letter by letter, with its accents and breathings. Resolve the print's ligatures and abbreviations into plain letters ("καὶ" for the κ-ligature, "ου" for the ȣ ligature, "στ" for ϛ, "γὰρ", "ἐστι"). A misprint stays as printed: do not correct the print to the author's known text. You may let the quoted author's words guide you in reading worn or small letters, but write the letters the image shows.
- Keep each line as a line. Keep everything the image confirms: the Latin words, the markup <i>…</i>, the long s "ſ", the line-end hyphen. Change only what the image shows is wrong.
- Replace a mark by the reading where the image shows it. Keep "[?]" for a letter, or "[...]" for words, that the image does not show (ink lost, blot, cut off). Do not guess.
- Greek is set upright: no <i> around Greek.

## Output

Write one JSON file to the output path with the Write tool, once, at the end:

{"places": [{"id": "G001",
  "lines": [{"scan": 31, "line": 9, "text": "<the whole line as printed>"}],
  "glosses": [{"greek": "<a Greek passage of the place as you now read it, as one string, line ends joined>", "translation": "<English>", "source": "<author and work if Grotius names them, else empty>", "note": "<empty, or a misprint of the print or a reading still in doubt>"}],
  "remark": ""}]}

- lines: every LINE of the place, in order, each with its scan and line number, the text corrected or unchanged.
- glosses: one item per Greek passage of the place as it now reads (a passage that runs on over the Latin words of the place is two passages). Give the English of the Greek you read; keep the present English where it is right. In note, state a misprint as "The print reads X (for Y)." Leave note empty when nothing is in doubt. Do not say "transcription".
- remark: short, or "" (for example "the place is blotted in this copy").

Do every place in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<batch>: <n> places, <n> lines changed, <n> marks left".
