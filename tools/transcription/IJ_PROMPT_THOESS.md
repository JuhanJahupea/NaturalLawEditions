# Reading capital I and J in four German texts of Thomasius (1705, 1707, 1724, 1725)

The texts are printed in Fraktur (black letter). Latin and other foreign words, names and citations are often set in roman or italic type inside the Fraktur. Fraktur has one capital for I and J. The transcription writes that Fraktur capital as "J" ("Jch", "Jn", "Jtem"). Roman and italic capitals are written as printed: "I" or "J".

At each place below the transcription has a word that begins with "I". You say in what type the print sets that capital.

## Input

A JSON file with `items`. Each item has `key`, `image`, `where` ("text" or "footnote"), `word`, `line`, `before` and `after`.

- `image`: a crop of the page round the line, or the whole page. Several items may share one image.
- `word`: the word as transcribed. `line`: the transcribed line that holds it; `before` and `after`: the lines above and below. Long s is written ſ; italics are not marked.

## Task

Open the image with the Read tool. Find `line` (use `before` and `after`), then the word in it. Look at its first letter.

- `face`:
  - "fraktur": the capital is the Fraktur letter (a black-letter form, like the capitals of the German words round it).
  - "roman": a roman capital I (a plain upright stroke with serifs), as in the Latin words.
  - "italic": an italic capital I.
  - "initial": a large decorated initial at the head of the text.
  - "unsure": you cannot tell.
- `reads`: the word as the print has it, with the transcription's rules: the Fraktur capital as "J", a roman or italic capital as printed ("I" or "J"). Long s as ſ. If another letter of the word differs from `word`, give it as printed and say so in `note`.

Never correct a misprint. If the word is not in the image, give face "unsure" and say "not in the image" in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "KIR25-196-1", "face": "fraktur", "reads": "Jch", "note": ""}]}

`note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> fraktur, <n> roman or italic, <n> unsure".
