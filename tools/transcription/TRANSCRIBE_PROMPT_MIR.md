# Transcribing pages of Turnbull's Philosophical Enquiry, London 1731 and 1732

George Turnbull's *Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ* was printed in London in 1731, 1732 and 1739. You transcribe pages of 1731 and 1732 from images of the prints.

## Input

A JSON file with `items`. Each item has `key`, `task` and `image` (a .jpg; for task "notes" it has a red label "1731 p. N, foot").
- task "page": the whole page (a title page, a preface, an advertisement, a table of contents, or a page of the text). Transcribe all of it, the notes at the foot too.
- task "notes": the foot of a page: one or more footnotes, each opening with a mark (*, †, ‡, ||, §, a, b). The crop may also show the last line of the text above the notes and the catchword below them: leave those out.

## How to transcribe

Open the image with the Read tool. Copy what is printed, line by line, one string per printed line.
- Letters and spelling exactly as printed: "connexion", "spight", "publick". Never modernize. Never correct a misprint.
- Long s as s. Ligatures (ct, st, ff, ae, oe) as plain letters. Greek in Greek letters.
- Words in capitals or small capitals: write them in capitals. Italics are not marked.
- A word divided at a line end: keep the hyphen as printed at the end of the line.
- Punctuation as printed. Footnote marks in the text: write them where they stand (*, †).
- Leave out the page number in brackets, the running head, the signature (A 2, B) and the catchword at the foot. Keep a heading (PART II., SECT. III., PREFACE, QUERIES).
- A title page: every line, rules and ornaments left out; write "[ornament]" for a printer's ornament only if it stands between lines of text.
- A word you cannot read: [?] for each unreadable letter, and say so in `note`.
- Footnotes ("page" and "notes"): each note on its own lines, opening with its mark as printed.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"items": [{"key": "p1731_02", "lines": ["PREFACE.", "IF a Preface or Apology is necessary in any case, it", "..."], "notes": ["* Matth. xii."], "note": ""}]}

- `lines`: the lines of the text (for task "notes": []).
- `notes`: the lines of the footnotes, in order ([] if none).
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> lines, <n> unreadable words".
